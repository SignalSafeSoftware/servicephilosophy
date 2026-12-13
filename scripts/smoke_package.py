#!/usr/bin/env python3
"""Build wheel/sdist, twine check, install wheel in a clean venv, verify imports."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path
from textwrap import dedent

ROOT = Path(__file__).resolve().parent.parent

IMPORT_MODULES = [
    "servicephilosophy",
    "servicephilosophy.repository",
    "servicephilosophy.protocols",
    "servicephilosophy.exceptions",
]

NAMED_IMPORTS: list[tuple[str, list[str]]] = [
    ("servicephilosophy", ["ServiceRepository", "ServiceRepositoryProtocol", "FactoryRequiredError"]),
    ("servicephilosophy.repository", ["ServiceRepository"]),
]

TYPED_PACKAGE = "servicephilosophy"


def run(cmd: list[str], *, cwd: Path | None = None) -> None:
    subprocess.run(cmd, cwd=cwd or ROOT, check=True)


def main() -> None:
    dist_dir = ROOT / "dist"
    if dist_dir.exists():
        shutil.rmtree(dist_dir)

    run([sys.executable, "-m", "build", "--no-isolation"])
    wheels = sorted(dist_dir.glob("*.whl"))
    if not wheels:
        raise SystemExit("smoke_package: no wheel produced")
    wheel = wheels[0]

    run([sys.executable, "-m", "twine", "check", "dist/*"])

    verify_sdist_contents(dist_dir)

    venv_dir = Path(tempfile.mkdtemp(prefix="smoke-venv-"))
    try:
        run([sys.executable, "-m", "venv", str(venv_dir)])
        pip = venv_dir / "bin" / "pip"
        run([str(pip), "install", "--no-deps", "--only-binary=:all:", str(wheel)])

        verify_installed_package(venv_dir / "bin" / "python")

        verify_py_typed(wheel)

        print(f"smoke_package: OK ({wheel.name})")
    finally:
        shutil.rmtree(venv_dir, ignore_errors=True)
        shutil.rmtree(dist_dir, ignore_errors=True)


def verify_installed_package(python: Path) -> None:
    """Use the consumer interpreter in isolated mode, never the source interpreter."""
    code = dedent(
        f"""
        import importlib
        import importlib.metadata
        from pathlib import Path
        import sys

        for name in {IMPORT_MODULES!r}:
            module = importlib.import_module(name)
            assert Path(module.__file__).is_relative_to(sys.prefix), module.__file__
        for name, exports in {NAMED_IMPORTS!r}:
            module = importlib.import_module(name)
            for export in exports:
                assert hasattr(module, export), (name, export)
        import servicephilosophy
        assert servicephilosophy.__version__ == importlib.metadata.version("servicephilosophy")
        assert not importlib.metadata.requires("servicephilosophy") or all(
            'extra ==' in value for value in importlib.metadata.requires("servicephilosophy")
        )
        factory = object()
        service = servicephilosophy.ServiceRepository(factory)
        assert service.factory is factory and service.maybe_factory is factory
        assert service.has_factory
        empty = servicephilosophy.ServiceRepository()
        assert not empty.has_factory and empty.maybe_factory is None
        try:
            empty.factory
        except servicephilosophy.FactoryRequiredError:
            pass
        else:
            raise AssertionError("An unconfigured factory must fail")
        """
    )
    run([str(python), "-I", "-c", code])


def verify_sdist_contents(dist_dir: Path) -> None:
    sdists = sorted(dist_dir.glob("*.tar.gz"))
    if not sdists:
        raise SystemExit("smoke_package: no sdist produced")

    with tarfile.open(sdists[0], "r:*") as archive:
        listing = archive.getnames()

    required_suffixes = ("README.md", "LICENSE", "py.typed")
    missing = [suffix for suffix in required_suffixes if not any(path.endswith(suffix) for path in listing)]
    if missing:
        raise SystemExit(f"smoke_package: sdist is missing required files: {missing}")

    test_paths = [entry for entry in listing if "/tests/" in entry or entry.endswith("/tests/")]
    if test_paths:
        raise SystemExit(
            f"smoke_package: sdist contains tests ({len(test_paths)} path(s), e.g. {test_paths[0]})",
        )

    print(f"sdist contents audit OK ({len(listing)} paths)")


def verify_py_typed(wheel: Path) -> None:
    with zipfile.ZipFile(wheel) as archive:
        typed_entries = [name for name in archive.namelist() if name.endswith("/py.typed")]
        if not typed_entries:
            raise SystemExit(f"smoke_package: missing py.typed in {wheel.name}")
        expected_prefix = TYPED_PACKAGE.replace(".", "/") + "/"
        if not any(entry.startswith(expected_prefix) for entry in typed_entries):
            raise SystemExit(
                f"smoke_package: py.typed not found under {TYPED_PACKAGE} in {wheel.name}",
            )


if __name__ == "__main__":
    main()

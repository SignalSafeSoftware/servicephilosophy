"""Verify artifact ownership checks and isolated consumer execution."""

from __future__ import annotations

import io
import runpy
import shutil
import subprocess
import sys
import tarfile
import zipfile
from collections.abc import Callable
from pathlib import Path
from unittest.mock import Mock

import pytest
from scripts import smoke_package


def make_sdist(path: Path, names: tuple[str, ...]) -> None:
    with tarfile.open(path, "w:gz") as archive:
        for name in names:
            info = tarfile.TarInfo("servicephilosophy-0.1.3/" + name)
            info.size = 1
            archive.addfile(info, io.BytesIO(b"x"))


def make_wheel(path: Path, names: tuple[str, ...] = ("servicephilosophy/py.typed",)) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        for name in names:
            archive.writestr(name, "")


@pytest.mark.parametrize("existing_dist", [False, True])
def test_main_builds_and_checks_consumer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, existing_dist: bool) -> None:
    monkeypatch.setattr(smoke_package, "ROOT", tmp_path)
    dist = tmp_path / "dist"
    if existing_dist:
        dist.mkdir()
    commands: list[list[str]] = []

    def fake_run(command: list[str], *, cwd: Path | None = None) -> None:
        commands.append(command)
        if command[1:] == ["-m", "build", "--no-isolation"]:
            dist.mkdir()
            make_wheel(dist / "package.whl")
            make_sdist(dist / "package.tar.gz", ("README.md", "LICENSE", "src/servicephilosophy/py.typed"))

    monkeypatch.setattr(smoke_package, "run", fake_run)
    smoke_package.main()
    assert not dist.exists()
    consumer = next(command for command in commands if "-I" in command)
    assert consumer[0] != sys.executable
    assert consumer[1:3] == ["-I", "-c"]
    assert "is_relative_to(sys.prefix)" in consumer[3]
    assert "importlib.metadata.requires" in consumer[3]


def test_main_requires_built_wheel(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(smoke_package, "ROOT", tmp_path)
    monkeypatch.setattr(smoke_package, "run", Mock())
    with pytest.raises(SystemExit, match="no wheel produced"):
        smoke_package.main()


@pytest.mark.parametrize(
    ("names", "message"),
    [
        (None, "no sdist produced"),
        (("README.md",), "missing required files"),
        (("README.md", "LICENSE", "py.typed", "tests/test_bad.py"), "sdist contains tests"),
    ],
)
def test_sdist_rejects_incomplete_or_test_payloads(tmp_path: Path, names: tuple[str, ...] | None, message: str) -> None:
    if names is not None:
        make_sdist(tmp_path / "package.tar.gz", names)
    with pytest.raises(SystemExit, match=message):
        smoke_package.verify_sdist_contents(tmp_path)


@pytest.mark.parametrize(
    ("names", "message"),
    [((), "missing py.typed"), (("other/py.typed",), "py.typed not found under servicephilosophy")],
)
def test_wheel_requires_owned_typing_marker(tmp_path: Path, names: tuple[str, ...], message: str) -> None:
    wheel = tmp_path / "package.whl"
    make_wheel(wheel, names)
    with pytest.raises(SystemExit, match=message):
        smoke_package.verify_py_typed(wheel)


def test_run_uses_checked_subprocess(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    process = Mock()
    monkeypatch.setattr(subprocess, "run", process)
    smoke_package.run(["python", "--version"], cwd=tmp_path)
    smoke_package.run(["python", "--version"])
    assert process.call_args_list[0].kwargs == {"cwd": tmp_path, "check": True}
    assert process.call_args_list[1].kwargs == {"cwd": smoke_package.ROOT, "check": True}


def test_cli_runs_main(monkeypatch: pytest.MonkeyPatch) -> None:
    process = Mock(side_effect=RuntimeError("build invoked"))
    monkeypatch.setattr(subprocess, "run", process)
    monkeypatch.setattr(shutil, "rmtree", Mock())
    with pytest.raises(RuntimeError, match="build invoked"):
        runpy.run_path(str(Path(smoke_package.__file__)), run_name="__main__")


def test_example_runs_from_cli() -> None:
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "docs/examples/factory_service.py"), run_name="__main__")


def test_example_requires_missing_factory_failure() -> None:
    namespace = runpy.run_path(str(Path(__file__).resolve().parents[1] / "docs/examples/factory_service.py"))
    namespace["main"].__globals__["GreetingService"].greet = lambda self: "hello"
    main: Callable[[], None] = namespace["main"]
    with pytest.raises(AssertionError, match="Factory access must reject"):
        main()

"""Covered CI helpers for complete dependency audits and coverage imports."""

from __future__ import annotations

import argparse
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def export_audit_requirements(root: Path) -> None:
    """Export every locked registry version, including other platforms, with hashes."""
    lock = tomllib.loads((root / "uv.lock").read_text(encoding="utf-8"))
    requirements = []
    for package in lock["package"]:
        if "registry" not in package["source"]:
            continue
        artifacts = [package.get("sdist"), *package.get("wheels", [])]
        hashes = sorted({artifact["hash"] for artifact in artifacts if artifact})
        if not hashes:
            raise ValueError(f"No hashes for {package['name']}")
        requirements.append(
            f"{package['name']}=={package['version']} " + " ".join(f"--hash={value}" for value in hashes)
        )
    if not requirements:
        raise ValueError("No locked registry versions to audit")
    (root / "audit-requirements.txt").write_text("\n".join(requirements) + "\n", encoding="utf-8")


def normalize_coverage(root: Path) -> None:
    """Resolve Coverage.py's multi-source filenames without changing hit counters."""
    report = root / "coverage.xml"
    tree = ET.parse(report)
    document = tree.getroot()
    sources = document.find("sources")
    if sources is None:
        raise ValueError("Coverage report has no source roots")
    classes = document.findall(".//class")
    if not classes:
        raise ValueError("Coverage report has no file records")
    bases = [root, root / "src", root / "scripts", root / "docs/examples"]
    before = [
        (item.tag, dict(item.attrib), item.text) for item in document.iter() if item.tag not in {"sources", "source"}
    ]
    for item in classes:
        filename = Path(item.attrib["filename"])
        if filename.is_absolute() or ".." in filename.parts:
            raise ValueError("Coverage filenames must stay inside the checkout")
        candidates = {base / filename for base in bases if (base / filename).is_file()}
        if len(candidates) != 1:
            raise ValueError(f"Coverage filename is missing or ambiguous: {filename}")
        item.set("filename", candidates.pop().relative_to(root).as_posix())
    sources.clear()
    ET.SubElement(sources, "source").text = "."
    after = [
        (item.tag, dict(item.attrib), item.text) for item in document.iter() if item.tag not in {"sources", "source"}
    ]
    assert len(before) == len(after), "Coverage normalization changed report structure"
    for old, new in zip(before, after, strict=True):
        if old[0] == "class":
            old[1].pop("filename")
            new[1].pop("filename")
        assert old == new, "Coverage normalization changed report counters"
    tree.write(report, encoding="utf-8", xml_declaration=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["audit", "coverage"])
    operation = parser.parse_args().operation
    if operation == "audit":
        export_audit_requirements(ROOT)
    else:
        normalize_coverage(ROOT)


if __name__ == "__main__":
    main()

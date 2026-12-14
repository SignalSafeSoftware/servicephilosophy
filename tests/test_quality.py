"""Verify CI audit completeness and lossless coverage path ownership."""

from __future__ import annotations

import runpy
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import Mock

import pytest
from scripts import quality


def test_audit_export_keeps_all_registry_versions_and_artifact_hashes(tmp_path: Path) -> None:
    (tmp_path / "uv.lock").write_text(
        """[[package]]
name = "local"
version = "1"
source = { editable = "." }
[[package]]
name = "tool"
version = "2"
source = { registry = "https://pypi.org/simple" }
sdist = { hash = "sha256:bbb" }
wheels = [{ hash = "sha256:aaa" }, { hash = "sha256:bbb" }]
[[package]]
name = "tool"
version = "3"
source = { registry = "https://pypi.org/simple" }
wheels = [{ hash = "sha256:ccc" }]
""",
        encoding="utf-8",
    )
    quality.export_audit_requirements(tmp_path)
    assert (tmp_path / "audit-requirements.txt").read_text(encoding="utf-8") == (
        "tool==2 --hash=sha256:aaa --hash=sha256:bbb\ntool==3 --hash=sha256:ccc\n"
    )


@pytest.mark.parametrize(
    ("lock", "message"),
    [
        ("package = []", "No locked registry versions"),
        (
            '[[package]]\nname="bad"\nsource={registry="https://pypi.org/simple"}\n',
            "No hashes for bad",
        ),
    ],
)
def test_audit_export_rejects_incomplete_lock(tmp_path: Path, lock: str, message: str) -> None:
    (tmp_path / "uv.lock").write_text(lock, encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        quality.export_audit_requirements(tmp_path)
    assert not (tmp_path / "audit-requirements.txt").exists()


def test_coverage_normalizes_each_source_and_preserves_all_counters(tmp_path: Path) -> None:
    paths = ["src/servicephilosophy/repository.py", "scripts/smoke_package.py", "docs/examples/factory_service.py"]
    for name in paths:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    report = tmp_path / "coverage.xml"
    report.write_text(
        '<coverage lines-covered="3" branches-covered="2"><sources><source>/old/root</source></sources>'
        "<packages><package><classes>"
        '<class filename="servicephilosophy/repository.py"><lines><line number="1" hits="1" branch="true" '
        'condition-coverage="100% (2/2)"/></lines></class>'
        '<class filename="smoke_package.py"><lines><line number="2" hits="7"/></lines></class>'
        '<class filename="factory_service.py"><lines><line number="3" hits="4"/></lines></class>'
        "</classes></package></packages></coverage>",
        encoding="utf-8",
    )
    before = ET.parse(report).getroot()
    quality.normalize_coverage(tmp_path)
    after = ET.parse(report).getroot()
    assert after.findtext("sources/source") == "."
    assert [item.attrib["filename"] for item in after.findall(".//class")] == paths
    assert after.attrib == before.attrib
    assert [line.attrib for line in after.findall(".//line")] == [line.attrib for line in before.findall(".//line")]
    # The normalized report can be imported again without changing its identity.
    normalized = report.read_bytes()
    quality.normalize_coverage(tmp_path)
    assert report.read_bytes() == normalized


@pytest.mark.parametrize(
    ("document", "message"),
    [
        ("<coverage/>", "no source roots"),
        ("<coverage><sources/></coverage>", "no file records"),
        ('<coverage><sources/><class filename="../outside.py"/></coverage>', "stay inside"),
        ('<coverage><sources/><class filename="/outside.py"/></coverage>', "stay inside"),
        ('<coverage><sources/><class filename="missing.py"/></coverage>', "missing or ambiguous"),
    ],
)
def test_coverage_rejects_invalid_report(tmp_path: Path, document: str, message: str) -> None:
    report = tmp_path / "coverage.xml"
    report.write_text(document, encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        quality.normalize_coverage(tmp_path)
    assert report.read_text(encoding="utf-8") == document


def test_coverage_rejects_ambiguous_file_ownership(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "ambiguous.py").touch()
    (tmp_path / "scripts/ambiguous.py").touch()
    report = tmp_path / "coverage.xml"
    report.write_text('<coverage><sources/><class filename="ambiguous.py"/></coverage>', encoding="utf-8")
    with pytest.raises(ValueError, match="missing or ambiguous"):
        quality.normalize_coverage(tmp_path)


@pytest.mark.parametrize("operation", ["audit", "coverage"])
def test_cli_routes_only_supported_operation(monkeypatch: pytest.MonkeyPatch, operation: str) -> None:
    audit, coverage = Mock(), Mock()
    monkeypatch.setattr(quality, "export_audit_requirements", audit)
    monkeypatch.setattr(quality, "normalize_coverage", coverage)
    monkeypatch.setattr(sys, "argv", ["quality.py", operation])
    quality.main()
    selected, other = (audit, coverage) if operation == "audit" else (coverage, audit)
    selected.assert_called_once_with(quality.ROOT)
    other.assert_not_called()


def test_cli_entrypoint_rejects_unknown_operation(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["quality.py", "unknown"])
    with pytest.raises(SystemExit) as result:
        runpy.run_path(str(Path(quality.__file__)), run_name="__main__")
    assert result.value.code == 2

#!/usr/bin/env python3
"""Validate traceable Markdown specifications and exported DOCX/XLSX IDs.

Uses only the Python standard library. Structural checks do not prove factual,
technical, security, legal, or semantic correctness.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
import tempfile
import unittest
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

ID_PATTERN = r"(?:DOC|SRC|REQ-F|REQ-NF|IMPL|AC|DEC|ASM|INF|REC|RISK|CFL|OPEN|RM|CHG|GOAL)-\d{3}"
ID_RE = re.compile(rf"\b{ID_PATTERN}\b")
HEADING_RE = re.compile(rf"^(#{{2,6}})\s+({ID_PATTERN})\b(.*)$")
FIELD_RE = re.compile(r"^\s*-\s*([A-Za-z][A-Za-z0-9-]*)\s*:\s*(.*?)\s*$")
RELATION_FIELDS = {
    "Document", "Trace", "Implements", "Verifies", "Derived-From",
    "Depends-On", "Conflicts-With", "Supersedes", "Mitigates",
    "Scheduled-In", "Between", "Goal-Ref",
}
REQUIRED_FIELDS = {
    "DOC": ("Title", "Location"),
    "SRC": ("Document", "Locator", "Excerpt", "Evidence-Type"),
    "REQ": ("Status", "Rationale", "Statement", "Trace"),
    "IMPL": ("Status", "Implements", "Method", "Rationale", "Alternatives", "Exceptions", "Trace"),
    "AC": ("Status", "Verifies", "Test", "Trace"),
    "DEC": ("Status", "Decision", "Rationale", "Trace"),
    "ASM": ("Status", "Statement"),
    "INF": ("Origin", "Status", "Statement", "Trace"),
    "REC": ("Origin", "Status", "Statement", "Trace"),
    "RISK": ("Status", "Description", "Mitigation"),
    "CFL": ("Status", "Severity", "Between", "Description", "Resolution"),
    "OPEN": ("Status", "Question"),
    "RM": ("Status", "Goal"),
    "CHG": ("Status", "Reason"),
    "GOAL": ("Status", "Statement"),
}
STATUS_ENUM = {
    "proposed", "draft", "planned", "open", "in-progress", "confirmed",
    "delivered", "approved", "resolved", "closed", "deprecated",
}
AUTHORITY_LEVELS = {"frozen", "contract", "working"}
CONFIRMED_STATUSES = {"confirmed", "delivered"}
UNCONFIRMED_STATUSES = {"proposed", "draft", "planned", "open"}


@dataclass
class Item:
    item_id: str
    kind: str
    line: int
    title: str
    fields: dict[str, str]


@dataclass
class Report:
    errors: list[str]
    warnings: list[str]

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)


def kind_of(item_id: str) -> str:
    return "REQ" if item_id.startswith("REQ-") else item_id.split("-", 1)[0]


def extract_ids(value: str) -> list[str]:
    return ID_RE.findall(value)


def parse_metadata(text: str) -> dict[str, str]:
    metadata: dict[str, str] = {}
    match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.DOTALL)
    if not match:
        return metadata
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip()
    return metadata


def parse_items(text: str) -> list[Item]:
    lines = text.splitlines()
    headings: list[tuple[int, re.Match[str]]] = []
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if match:
            headings.append((index, match))

    items: list[Item] = []
    for position, (start, match) in enumerate(headings):
        end = headings[position + 1][0] if position + 1 < len(headings) else len(lines)
        item_id = match.group(2)
        fields: dict[str, str] = {}
        for line in lines[start + 1:end]:
            field = FIELD_RE.match(line)
            if field:
                fields[field.group(1)] = field.group(2)
        items.append(Item(item_id, kind_of(item_id), start + 1, match.group(3).strip(), fields))
    return items


def validate_markdown(
    text: str,
    baseline: bool = False,
    governance: bool = False,
    external_ids: set[str] | None = None,
) -> Report:
    report = Report([], [])
    items = parse_items(text)
    metadata = parse_metadata(text)

    if not items:
        report.error("No traceable item headings found.")
        return report
    if not metadata.get("product"):
        report.error("Missing frontmatter field: product")
    if not metadata.get("version"):
        report.error("Missing frontmatter field: version")
    if not metadata.get("status"):
        report.error("Missing frontmatter field: status")

    counts = Counter(item.item_id for item in items)
    by_id: dict[str, Item] = {}
    for item in items:
        if counts[item.item_id] > 1:
            report.error(f"Line {item.line}: duplicate ID {item.item_id}")
        else:
            by_id[item.item_id] = item

    for item in items:
        for field in REQUIRED_FIELDS.get(item.kind, ()):
            if not item.fields.get(field):
                report.error(f"Line {item.line}: {item.item_id} missing field {field}")

        status_raw = item.fields.get("Status", "").strip()
        status_value = status_raw.lower()
        if status_value and status_value not in STATUS_ENUM:
            message = f"Line {item.line}: {item.item_id} uses unknown Status '{status_raw}'"
            if governance:
                report.error(message)
            else:
                report.warning(message)

        authority = item.fields.get("Authority-Level", "").strip().lower()
        if authority and authority not in AUTHORITY_LEVELS:
            report.error(
                f"Line {item.line}: {item.item_id} uses unknown Authority-Level "
                f"'{item.fields.get('Authority-Level')}'"
            )

        if governance:
            if item.kind == "REQ" and status_value != "deprecated":
                goal_ref = item.fields.get("Goal-Ref", "")
                if not goal_ref:
                    report.error(f"Line {item.line}: {item.item_id} missing Goal-Ref under governance mode")
                elif not any(target.startswith("GOAL-") for target in extract_ids(goal_ref)):
                    report.error(f"Line {item.line}: {item.item_id} Goal-Ref must reference a GOAL ID")
            if item.kind in {"CFL", "OPEN"} and not item.fields.get("Default-If-Undecided"):
                report.error(
                    f"Line {item.line}: {item.item_id} missing Default-If-Undecided under governance mode"
                )
            if item.kind == "REQ" and status_value == "confirmed" and not item.fields.get("Invalidation-Condition"):
                report.warning(
                    f"Line {item.line}: {item.item_id} is Confirmed without Invalidation-Condition"
                )
            invalidation = item.fields.get("Invalidation-Condition", "").strip()
            if invalidation and invalidation.lower() != "never" and not invalidation.lower().startswith("when "):
                report.warning(
                    f"Line {item.line}: {item.item_id} Invalidation-Condition should start with 'When ' or be 'Never'"
                )

        for field in RELATION_FIELDS:
            value = item.fields.get(field, "")
            for target in extract_ids(value):
                if target not in by_id:
                    if external_ids and target in external_ids:
                        continue
                    message = f"Line {item.line}: {item.item_id} has unknown {field} reference {target}"
                    if field == "Supersedes":
                        report.warning(message + "; cross-version target must be verified")
                    else:
                        report.error(message)

        if item.kind == "SRC":
            document_ids = extract_ids(item.fields.get("Document", ""))
            if len(document_ids) != 1 or not document_ids[0].startswith("DOC-"):
                report.error(f"Line {item.line}: {item.item_id} must reference exactly one DOC ID")

        if item.kind in {"REQ", "IMPL", "AC"}:
            trace = item.fields.get("Trace", "")
            source_ids = [value for value in extract_ids(trace) if value.startswith("SRC-")]
            proposed_ai = (
                item.fields.get("Origin") == "AI-supplement"
                and item.fields.get("Status", "").lower() == "proposed"
            )
            if "NONE" in trace.upper():
                if extract_ids(trace):
                    report.error(f"Line {item.line}: {item.item_id} cannot combine Trace NONE with IDs")
                if not proposed_ai:
                    report.error(f"Line {item.line}: {item.item_id} uses Trace NONE without proposed AI-supplement status")
            elif not source_ids:
                if proposed_ai:
                    report.warning(f"Line {item.line}: {item.item_id} is a proposal without direct SRC evidence")
                else:
                    report.error(f"Line {item.line}: {item.item_id} has no direct SRC in Trace")

        if item.kind in {"INF", "REC"}:
            if item.fields.get("Origin") != "AI-supplement":
                report.error(f"Line {item.line}: {item.item_id} must use Origin: AI-supplement")
            if item.fields.get("Status", "").lower() != "proposed":
                report.warning(f"Line {item.line}: confirmed {item.kind} content should be converted to DEC/REQ with confirmation evidence")

        if item.kind == "DEC":
            sources = [value for value in extract_ids(item.fields.get("Trace", "")) if value.startswith("SRC-")]
            if not sources:
                report.error(f"Line {item.line}: {item.item_id} requires confirmation SRC evidence")

        if item.kind == "IMPL":
            requirements = [value for value in extract_ids(item.fields.get("Implements", "")) if value.startswith("REQ-")]
            if not requirements:
                report.error(f"Line {item.line}: {item.item_id} must implement at least one REQ")

        if item.kind == "AC":
            requirements = [value for value in extract_ids(item.fields.get("Verifies", "")) if value.startswith("REQ-")]
            if not requirements:
                report.error(f"Line {item.line}: {item.item_id} must verify at least one REQ")

        if item.kind == "CFL" and len(extract_ids(item.fields.get("Between", ""))) < 2:
            report.error(f"Line {item.line}: {item.item_id} must identify at least two conflicting IDs")

    implementations: dict[str, list[str]] = defaultdict(list)
    verifications: dict[str, list[str]] = defaultdict(list)
    used_sources: set[str] = set()
    for item in items:
        if item.kind == "IMPL":
            for target in extract_ids(item.fields.get("Implements", "")):
                if target.startswith("REQ-"):
                    implementations[target].append(item.item_id)
        if item.kind == "AC":
            for target in extract_ids(item.fields.get("Verifies", "")):
                if target.startswith("REQ-"):
                    verifications[target].append(item.item_id)
        for field in RELATION_FIELDS:
            used_sources.update(value for value in extract_ids(item.fields.get(field, "")) if value.startswith("SRC-"))

    if governance:
        for item in items:
            if item.kind != "REQ":
                continue
            req_status = item.fields.get("Status", "").strip().lower()
            if req_status not in UNCONFIRMED_STATUSES:
                continue
            for child_id in implementations.get(item.item_id, []) + verifications.get(item.item_id, []):
                child = by_id.get(child_id)
                if child is None:
                    continue
                child_status = child.fields.get("Status", "").strip().lower()
                if child_status in CONFIRMED_STATUSES:
                    report.error(
                        f"Line {child.line}: {child_id} is {child.fields.get('Status')} "
                        f"but its requirement {item.item_id} is {item.fields.get('Status')}"
                    )

    for item in items:
        if item.kind == "REQ" and item.fields.get("Status", "").lower() != "deprecated":
            if not implementations.get(item.item_id):
                report.error(f"Line {item.line}: {item.item_id} has no IMPL")
            if not verifications.get(item.item_id):
                report.error(f"Line {item.line}: {item.item_id} has no AC")
        if item.kind == "SRC" and item.item_id not in used_sources and not item.fields.get("Exclusion-Reason"):
            report.warning(f"Line {item.line}: unused {item.item_id} requires usage or Exclusion-Reason")

    if baseline:
        if metadata.get("status", "").lower() != "baseline":
            report.error("Baseline check requires frontmatter status: Baseline")
        for item in items:
            status = item.fields.get("Status", "").lower()
            if item.kind in {"REQ", "IMPL", "AC"} and status in {"draft", "proposed", ""}:
                report.error(f"Line {item.line}: baseline contains non-confirmed {item.item_id}")
            if item.kind == "CFL" and item.fields.get("Severity", "").lower() == "blocker" and status not in {"resolved", "closed"}:
                report.error(f"Line {item.line}: unresolved blocker conflict {item.item_id}")
            if item.kind == "OPEN" and status not in {"resolved", "closed"}:
                severity = item.fields.get("Severity", "").lower()
                category = item.fields.get("Category", "").lower()
                if severity == "blocker" or category in {"safety", "security", "privacy", "compliance"}:
                    report.error(f"Line {item.line}: unresolved critical open item {item.item_id}")

    return report


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def read_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    paragraphs = []
    for paragraph in root.iter():
        if local_name(paragraph.tag) == "p":
            paragraphs.append("".join(node.text or "" for node in paragraph.iter() if local_name(node.tag) == "t"))
    return "\n".join(paragraphs)


def read_xlsx_text(path: Path) -> str:
    texts: list[str] = []
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for entry in root:
                texts.append("".join(node.text or "" for node in entry.iter() if local_name(node.tag) == "t"))
        for name in sorted(names):
            if name.startswith("xl/worksheets/") and name.endswith(".xml"):
                root = ET.fromstring(archive.read(name))
                for cell in root.iter():
                    if local_name(cell.tag) != "c":
                        continue
                    if cell.attrib.get("t") == "inlineStr":
                        texts.append("".join(node.text or "" for node in cell.iter() if local_name(node.tag) == "t"))
                    else:
                        value = next((node.text for node in cell if local_name(node.tag) == "v"), None)
                        if value:
                            texts.append(value)
    return "\n".join(texts)


def compare_export_ids(defined_ids: set[str], path: Path, export_type: str) -> Report:
    report = Report([], [])
    try:
        text = read_docx_text(path) if export_type == "DOCX" else read_xlsx_text(path)
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        report.error(f"{export_type} cannot be read: {path}: {exc}")
        return report
    exported_ids = set(extract_ids(text))
    for item_id in sorted(defined_ids - exported_ids):
        report.error(f"{export_type} missing ID {item_id}")
    for item_id in sorted(exported_ids - defined_ids):
        report.error(f"{export_type} contains undefined ID {item_id}")
    return report


VALID_SPEC = """---
product: Demo
version: 1.0.0
status: Draft
---
#### DOC-001｜Source
- Title: Source
- Location: controlled://source
#### SRC-001｜Requirement
- Document: DOC-001
- Locator: section 1
- Excerpt: Exact excerpt
- Evidence-Type: Requirement
#### REQ-F-001｜Feature
- Status: Confirmed
- Rationale: User value
- Statement: The system shall do X
- Trace: SRC-001
#### IMPL-001｜Implementation
- Status: Confirmed
- Implements: REQ-F-001
- Method: Deterministic process
- Rationale: Fits constraints
- Alternatives: Alternative rejected with reason
- Exceptions: Retry and recovery
- Trace: SRC-001
#### AC-001｜Acceptance
- Status: Confirmed
- Verifies: REQ-F-001,IMPL-001
- Test: Given X, when Y, then Z
- Trace: SRC-001
"""


class ValidatorTests(unittest.TestCase):
    def test_valid_spec(self) -> None:
        report = validate_markdown(VALID_SPEC)
        self.assertEqual([], report.errors)
        self.assertEqual([], report.warnings)

    def test_duplicate_id(self) -> None:
        report = validate_markdown(VALID_SPEC + "\n#### REQ-F-001｜Duplicate\n")
        self.assertTrue(any("duplicate ID" in error for error in report.errors))

    def test_broken_reference_and_missing_implementation(self) -> None:
        broken = VALID_SPEC.replace("Implements: REQ-F-001", "Implements: REQ-F-999")
        report = validate_markdown(broken)
        self.assertTrue(any("unknown Implements reference" in error for error in report.errors))
        self.assertTrue(any("REQ-F-001 has no IMPL" in error for error in report.errors))

    def test_ai_proposal_without_source_is_explicitly_allowed(self) -> None:
        proposal = VALID_SPEC + """\n#### REC-001｜Proposal
- Origin: AI-supplement
- Status: Proposed
- Statement: Optional recommendation
- Trace: NONE
"""
        report = validate_markdown(proposal)
        self.assertEqual([], report.errors)

    def test_baseline_requires_baseline_metadata(self) -> None:
        report = validate_markdown(VALID_SPEC, baseline=True)
        self.assertTrue(any("status: Baseline" in error for error in report.errors))

    def test_docx_run_boundaries_do_not_break_ids(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.docx"
            xml = """<w:document xmlns:w="urn:test"><w:body><w:p><w:r><w:t>REQ-F-</w:t></w:r><w:r><w:t>001</w:t></w:r></w:p></w:body></w:document>"""
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            self.assertEqual(["REQ-F-001"], extract_ids(read_docx_text(path)))

    def test_xlsx_shared_and_inline_ids(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.xlsx"
            shared = """<sst xmlns="urn:test"><si><t>REQ-F-001</t></si></sst>"""
            sheet = """<worksheet xmlns="urn:test"><sheetData><row><c t="inlineStr"><is><t>IMPL-001</t></is></c></row></sheetData></worksheet>"""
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("xl/sharedStrings.xml", shared)
                archive.writestr("xl/worksheets/sheet1.xml", sheet)
            self.assertEqual(["IMPL-001", "REQ-F-001"], sorted(extract_ids(read_xlsx_text(path))))

    def test_export_comparison_detects_missing_ids(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.docx"
            xml = """<w:document xmlns:w="urn:test"><w:body><w:p><w:r><w:t>REQ-F-001</w:t></w:r></w:p></w:body></w:document>"""
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            report = compare_export_ids({"REQ-F-001", "IMPL-001"}, path, "DOCX")
            self.assertEqual(["DOCX missing ID IMPL-001"], report.errors)

    def test_unknown_status_is_warning_without_governance(self) -> None:
        spec = VALID_SPEC.replace(
            "- Status: Confirmed\n- Rationale: User value",
            "- Status: Weird\n- Rationale: User value",
        )
        report = validate_markdown(spec)
        self.assertTrue(any("unknown Status" in warning for warning in report.warnings))

    def test_governance_requires_goal_ref(self) -> None:
        report = validate_markdown(VALID_SPEC, governance=True)
        self.assertTrue(any("missing Goal-Ref" in error for error in report.errors))

    def test_governance_status_invariant(self) -> None:
        spec = VALID_SPEC.replace(
            "- Status: Confirmed\n- Rationale: User value",
            "- Status: Draft\n- Rationale: User value",
        )
        report = validate_markdown(spec, governance=True)
        self.assertTrue(any("is Confirmed but its requirement" in error for error in report.errors))

    def test_governance_passes_with_required_fields(self) -> None:
        spec = VALID_SPEC + """#### GOAL-001｜Goal
- Status: Confirmed
- Statement: Ship the thing
#### OPEN-001｜Open question
- Status: Open
- Question: Which threshold?
- Default-If-Undecided: Use the stricter threshold
"""
        spec = spec.replace(
            "- Trace: SRC-001\n#### IMPL-001",
            "- Trace: SRC-001\n- Goal-Ref: GOAL-001\n- Invalidation-Condition: Never\n#### IMPL-001",
        )
        report = validate_markdown(spec, governance=True)
        self.assertEqual([], report.errors)
        self.assertEqual([], report.warnings)

    def test_external_ids_allow_cross_file_goal_ref(self) -> None:
        spec = VALID_SPEC.replace(
            "- Trace: SRC-001\n#### IMPL-001",
            "- Trace: SRC-001\n- Goal-Ref: GOAL-001\n- Invalidation-Condition: Never\n#### IMPL-001",
        )
        report = validate_markdown(spec, governance=True, external_ids={"GOAL-001"})
        self.assertEqual([], report.errors)
        self.assertEqual([], report.warnings)


def merge_reports(target: Report, source: Report) -> None:
    target.errors.extend(source.errors)
    target.warnings.extend(source.warnings)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markdown", nargs="?", type=Path, help="Canonical Markdown specification")
    parser.add_argument("--baseline", action="store_true", help="Enforce additional baseline gates")
    parser.add_argument("--governance", action="store_true", help="Enforce multi-agent governance checks")
    parser.add_argument(
        "--include", type=Path, action="append", default=[],
        help="Extra Markdown file whose IDs are accepted as external references",
    )
    parser.add_argument("--docx", type=Path, help="Optionally compare DOCX item IDs")
    parser.add_argument("--xlsx", type=Path, help="Optionally compare XLSX item IDs")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = parser.parse_args(argv)

    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ValidatorTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    if not args.markdown:
        parser.error("markdown is required unless --self-test is used")

    try:
        raw = args.markdown.read_bytes()
        text = raw.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: cannot read Markdown: {exc}")
        return 2

    print(f"Markdown SHA-256: {hashlib.sha256(raw).hexdigest()}")
    external_ids: set[str] = set()
    for include_path in args.include:
        try:
            include_text = include_path.read_text(encoding="utf-8-sig")
        except OSError as exc:
            print(f"ERROR: cannot read include {include_path}: {exc}")
            return 2
        external_ids.update(item.item_id for item in parse_items(include_text))
    report = validate_markdown(
        text,
        baseline=args.baseline,
        governance=args.governance,
        external_ids=external_ids,
    )
    defined_ids = {item.item_id for item in parse_items(text)}
    if args.docx:
        merge_reports(report, compare_export_ids(defined_ids, args.docx, "DOCX"))
    if args.xlsx:
        merge_reports(report, compare_export_ids(defined_ids, args.xlsx, "XLSX"))

    for message in report.errors:
        print(f"ERROR: {message}")
    for message in report.warnings:
        print(f"WARNING: {message}")
    print(f"Items: {len(defined_ids)} | Errors: {len(report.errors)} | Warnings: {len(report.warnings)}")
    print("Scope: structural and ID checks only; factual, semantic, security, and compliance review remains required.")
    return 1 if report.errors else 0


if __name__ == "__main__":
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())

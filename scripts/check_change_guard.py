#!/usr/bin/env python3
"""Guard protected specification layers against unauthorized edits.

Deterministic, standard-library only. Inspects a git diff range:
1. Protected paths (e.g. GOAL.md, spec/) changed without a proposal file and a
   CHANGELOG update in the same change -> Error.
2. CHANGELOG.md history rewritten (removed lines) -> Error.

This proves change authorization, not semantic correctness.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import unittest
from pathlib import Path

CHG_RE = re.compile(r"CHG-\d{3}")


def run_git(repo: Path, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def is_protected(path: str, prefixes: list[str]) -> bool:
    normalized = path.replace("\\", "/")
    for prefix in prefixes:
        cleaned = prefix.strip().replace("\\", "/").rstrip("/")
        if not cleaned:
            continue
        if normalized == cleaned or normalized.startswith(cleaned + "/"):
            return True
    return False


def split_diff_lines(diff_text: str) -> tuple[list[str], list[str]]:
    added: list[str] = []
    removed: list[str] = []
    for line in diff_text.splitlines():
        if line.startswith("+++") or line.startswith("---"):
            continue
        if line.startswith("+"):
            added.append(line[1:])
        elif line.startswith("-"):
            removed.append(line[1:])
    return added, removed


def evaluate_change(
    changed: list[str],
    changelog_added: list[str],
    changelog_removed: list[str],
    protected_prefixes: list[str],
    proposals_dir: str,
    changelog_path: str,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    protected_changed = [f for f in changed if is_protected(f, protected_prefixes)]
    proposals_changed = [f for f in changed if is_protected(f, [proposals_dir])]
    changelog_changed = changelog_path in changed

    if protected_changed:
        if not proposals_changed:
            errors.append(
                "Protected paths changed without a proposal: "
                + ", ".join(sorted(protected_changed))
            )
        if not changelog_changed:
            errors.append(f"Protected paths changed without updating {changelog_path}")

    if changelog_changed:
        meaningful_removed = [
            line for line in changelog_removed if line.strip() and line.strip() != "---"
        ]
        if meaningful_removed:
            errors.append(
                f"{changelog_path} is append-only; "
                f"{len(meaningful_removed)} history line(s) removed or rewritten"
            )
        chg_lines = [line for line in changelog_added if CHG_RE.search(line)]
        if protected_changed and not chg_lines:
            errors.append(f"{changelog_path} has no new CHG entry for the protected change")
        elif protected_changed and chg_lines:
            tokens = [Path(p).name for p in protected_changed] + ["PROP-"]
            if not any(any(token in line for token in tokens) for line in chg_lines):
                warnings.append("New CHG entry does not mention the proposal or protected path")

    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."), help="Git repository root")
    parser.add_argument("--base", default="HEAD~1", help="Base revision of the diff range")
    parser.add_argument("--head", default="HEAD", help="Head revision of the diff range")
    parser.add_argument("--protected", default="GOAL.md,spec", help="Comma-separated protected paths")
    parser.add_argument("--proposals", default="proposals", help="Proposal directory")
    parser.add_argument("--changelog", default="CHANGELOG.md", help="Append-only changelog path")
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = parser.parse_args(argv)

    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(GuardTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    prefixes = [part for part in args.protected.split(",") if part.strip()]
    try:
        changed = [
            line.strip()
            for line in run_git(args.repo, ["diff", "--name-only", args.base, args.head]).splitlines()
            if line.strip()
        ]
        changelog_added: list[str] = []
        changelog_removed: list[str] = []
        if args.changelog in changed:
            diff = run_git(
                args.repo,
                ["diff", "-U0", args.base, args.head, "--", args.changelog],
            )
            changelog_added, changelog_removed = split_diff_lines(diff)
    except RuntimeError as exc:
        print(f"ERROR: {exc}")
        return 2

    errors, warnings = evaluate_change(
        changed, changelog_added, changelog_removed, prefixes, args.proposals, args.changelog
    )
    protected_changed = [f for f in changed if is_protected(f, prefixes)]
    print(f"Range: {args.base}..{args.head}")
    print(f"Changed files: {len(changed)}")
    print(f"Protected changed: {', '.join(sorted(protected_changed)) if protected_changed else 'none'}")
    for message in errors:
        print(f"ERROR: {message}")
    for message in warnings:
        print(f"WARNING: {message}")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    print("Scope: change authorization only; semantic consistency still requires review.")
    return 1 if errors else 0


class GuardTests(unittest.TestCase):
    def test_protected_prefix_matching(self) -> None:
        self.assertTrue(is_protected("spec/ocr.md", ["spec"]))
        self.assertTrue(is_protected("GOAL.md", ["GOAL.md"]))
        self.assertFalse(is_protected("work/ocr.md", ["spec", "GOAL.md"]))
        self.assertFalse(is_protected("specification.md", ["spec"]))

    def test_diff_line_parsing(self) -> None:
        diff = "--- a/CHANGELOG.md\n+++ b/CHANGELOG.md\n@@ -1 +1 @@\n-old\n+new\n"
        added, removed = split_diff_lines(diff)
        self.assertEqual(["new"], added)
        self.assertEqual(["old"], removed)

    def test_protected_change_without_proposal_errors(self) -> None:
        errors, _ = evaluate_change(
            ["spec/ocr.md"], ["| CHG-002 | PROP-002 | ... |"], [], ["spec", "GOAL.md"],
            "proposals", "CHANGELOG.md",
        )
        self.assertTrue(any("without a proposal" in error for error in errors))

    def test_append_only_violation(self) -> None:
        errors, _ = evaluate_change(
            ["CHANGELOG.md"], [], ["| old row |"], ["spec"], "proposals", "CHANGELOG.md",
        )
        self.assertTrue(any("append-only" in error for error in errors))

    def test_valid_change_passes(self) -> None:
        errors, warnings = evaluate_change(
            ["spec/ocr.md", "proposals/PROP-002.md", "CHANGELOG.md"],
            ["| 2026-12-18 | CHG-002 | PROP-002 | human | REQ-F-001 | x |"],
            [],
            ["spec", "GOAL.md"],
            "proposals",
            "CHANGELOG.md",
        )
        self.assertEqual([], errors)
        self.assertEqual([], warnings)


if __name__ == "__main__":
    if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())

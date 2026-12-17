#!/usr/bin/env python3
"""Boundary tests for render_report.HEX64 (issue #225).

HEX64 is the regex that accepts a finding fingerprint from a report and from a previous
state marker: exactly 64 lowercase hexadecimal characters, anchored at both ends. These
tests pin the exact pattern, the 63/64/65 character length boundary, the lowercase-only
alphabet boundary, anchored matching, and the refusal collect_findings() raises for a
representative non-matching value. No production code changed: escaping and the hidden
state comment are untouched.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402


def _report_with_fingerprint(fingerprint: object) -> dict:
    return {
        "accounts": [
            {
                "snapshot": {"id": "GBQHXYDEJD6NEIUQ5NYDBVNTRCACJXMLO32JUQHBGO524NMVYOMIN5CP"},
                "findings": [
                    {
                        "severity": "high",
                        "fingerprint": fingerprint,
                        "rule_id": "flag-drift",
                        "message": "drift",
                    }
                ],
            }
        ]
    }


class TestHex64Boundary(unittest.TestCase):
    """Pin boundary and non-boundary matching for HEX64."""

    def test_representative_pattern_is_compiled_exactly(self) -> None:
        self.assertIsInstance(render_report.HEX64, re.Pattern)
        self.assertEqual(render_report.HEX64.pattern, r"^[0-9a-f]{64}$")

    def test_boundary_64_character_lowercase_hex_matches(self) -> None:
        samples = ["0" * 64, "9" * 64, "a" * 64, "f" * 64, "0123456789abcdef" * 4]
        for sample in samples:
            with self.subTest(sample=sample[:8]):
                self.assertIsNotNone(render_report.HEX64.match(sample))
                self.assertIsNotNone(render_report.HEX64.fullmatch(sample))
                self.assertIsNotNone(render_report.HEX64.search(sample))

    def test_boundary_length_63_and_65_do_not_match(self) -> None:
        for sample in ("a" * 63, "a" * 65, "0" * 63, "0" * 65, ""):
            with self.subTest(length=len(sample)):
                self.assertIsNone(render_report.HEX64.match(sample))
                self.assertIsNone(render_report.HEX64.fullmatch(sample))

    def test_boundary_uppercase_hex_does_not_match(self) -> None:
        for sample in ("A" * 64, "F" * 64, "a" * 63 + "B", "0123456789ABCDEF" * 4):
            with self.subTest(sample=sample[:8]):
                self.assertIsNone(render_report.HEX64.match(sample))

    def test_boundary_non_hex_characters_do_not_match(self) -> None:
        samples = ["g" * 64, "G" * 64, "z" * 64, "a" * 63 + "g", "a" * 63 + " ", " " + "a" * 63]
        for sample in samples:
            with self.subTest(sample=repr(sample[:8])):
                self.assertIsNone(render_report.HEX64.match(sample))

    def test_boundary_anchors_refuse_prefix_and_suffix_extensions(self) -> None:
        valid = "a" * 64
        self.assertIsNone(render_report.HEX64.match("x" + valid))
        self.assertIsNone(render_report.HEX64.match(valid + "b"))
        self.assertIsNone(render_report.HEX64.match(" " + valid))
        self.assertIsNone(render_report.HEX64.match(valid + " "))
        self.assertIsNone(render_report.HEX64.search("x" + valid + "b"))

    def test_boundary_collect_findings_accepts_64_hex_and_refuses_non_matches(self) -> None:
        valid = render_report.collect_findings(
            _report_with_fingerprint("a" * 64), Path("report.json")
        )
        self.assertEqual(len(valid), 1)
        self.assertEqual(valid[0]["fingerprint"], "a" * 64)
        for fingerprint in ("a" * 63, "a" * 65, "A" * 64, "g" * 64, "", None):
            with (
                self.subTest(fingerprint=fingerprint),
                self.assertRaises(render_report.Refused),
            ):
                render_report.collect_findings(
                    _report_with_fingerprint(fingerprint), Path("report.json")
                )


if __name__ == "__main__":
    unittest.main()

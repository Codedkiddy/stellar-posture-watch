#!/usr/bin/env python3
"""Focused boundary tests for render_report.HEX64 (issue #225).

HEX64 is the compiled regex render_report uses to accept a finding fingerprint or a
state-marker fingerprint: exactly 64 lowercase hexadecimal characters anchored at both
ends. A loosened pattern would let a non-hex or wrong-length fingerprint through to the
body and hidden state comment; a tightened one would refuse real fingerprints. These
tests pin the exact pattern and its length, case, charset and anchor boundaries using
the standard library only and no network.
"""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402

REAL_FINGERPRINT = "b03faa6106f2405560196e0cad9e0bb74cab9c08d798877c0d795019bddd43d6"


class TestHex64Boundary(unittest.TestCase):
    """Pin boundary and non-boundary matching for HEX64."""

    def test_pattern_is_compiled_regex_with_exact_source(self) -> None:
        self.assertIsInstance(render_report.HEX64, re.Pattern)
        self.assertEqual(render_report.HEX64.pattern, r"^[0-9a-f]{64}$")
        self.assertEqual(render_report.HEX64.flags & re.IGNORECASE, 0)

    def test_boundary_exact_64_lowercase_hex_matches(self) -> None:
        for sample in ("0" * 64, "f" * 64, "0123456789abcdef" * 4):
            with self.subTest(sample=sample):
                self.assertIsNotNone(render_report.HEX64.match(sample))
                self.assertIsNotNone(render_report.HEX64.search(sample))
                self.assertEqual(render_report.HEX64.match(sample).span(), (0, 64))

    def test_boundary_63_and_65_characters_do_not_match(self) -> None:
        for sample in ("a" * 63, "a" * 65, "0" * 63, "f" * 65):
            with self.subTest(length=len(sample)):
                self.assertIsNone(render_report.HEX64.match(sample))
                self.assertIsNone(render_report.HEX64.search(sample))

    def test_boundary_uppercase_hex_does_not_match(self) -> None:
        for sample in ("A" * 64, REAL_FINGERPRINT.upper(), "abcdef" * 10 + "ABCD"):
            with self.subTest(sample=sample):
                self.assertIsNone(render_report.HEX64.match(sample))
                self.assertIsNone(render_report.HEX64.search(sample))

    def test_boundary_non_hex_characters_do_not_match(self) -> None:
        for sample in ("g" * 64, " " * 64, "-" * 64, "a" * 63 + "G", "\n" * 64):
            with self.subTest(sample=sample):
                self.assertIsNone(render_report.HEX64.match(sample))
                self.assertIsNone(render_report.HEX64.search(sample))

    def test_boundary_anchors_reject_whitespace_and_embedded_matches(self) -> None:
        for sample in (
            "",
            " " + "a" * 64,
            "a" * 64 + " ",
            " " + "a" * 63,
            "a" * 63 + " ",
            "a" * 32 + "\n" + "a" * 32,
            "x" + "a" * 64,
            "a" * 64 + "x",
            "a" * 64 + "\n\n",
        ):
            with self.subTest(sample=repr(sample)):
                self.assertIsNone(render_report.HEX64.match(sample))
                self.assertIsNone(render_report.HEX64.search(sample))

    def test_boundary_trailing_single_newline_is_accepted_by_dollar_anchor(self) -> None:
        # Python's `$` also matches just before a trailing newline; match() pins that
        # boundary so a switch to fullmatch() or \Z is a visible behaviour change.
        sample = "a" * 64 + "\n"
        found = render_report.HEX64.match(sample)
        self.assertIsNotNone(found)
        assert found is not None
        self.assertEqual(found.span(), (0, 64))
        self.assertEqual(found.group(0), "a" * 64)
        self.assertIsNone(render_report.HEX64.fullmatch(sample))

    def test_non_boundary_representative_fingerprint_matches(self) -> None:
        self.assertIsNotNone(render_report.HEX64.match(REAL_FINGERPRINT))
        self.assertEqual(len(REAL_FINGERPRINT), 64)
        self.assertEqual(
            render_report.HEX64.sub("<fp>", REAL_FINGERPRINT),
            "<fp>",
        )


if __name__ == "__main__":
    unittest.main()

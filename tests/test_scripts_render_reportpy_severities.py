#!/usr/bin/env python3
"""Focused boundary tests for render_report.SEVERITIES (issue #222).

SEVERITIES is the tuple of severity names render_report accepts from a report or a
previous state marker. It is the allow-list decode_state() and sarif_rows() consult
before a finding is rendered, so a renamed, added or reordered severity would change
what the renderer accepts without any caller test noticing. These tests pin the exact
tuple and its membership boundaries using the standard library only and no network.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402


class TestSeveritiesBoundary(unittest.TestCase):
    """Pin boundary and non-boundary membership for SEVERITIES."""

    def test_exact_tuple_value_and_type(self) -> None:
        value = render_report.SEVERITIES
        self.assertIsInstance(value, tuple)
        self.assertEqual(value, ("high", "warn"))
        self.assertEqual(len(value), 2)
        self.assertEqual(len(set(value)), 2)

    def test_boundary_first_and_last_entries_are_accepted(self) -> None:
        first = render_report.SEVERITIES[0]
        last = render_report.SEVERITIES[-1]
        self.assertEqual(first, "high")
        self.assertEqual(last, "warn")
        self.assertIn(first, render_report.SEVERITIES)
        self.assertIn(last, render_report.SEVERITIES)

    def test_boundary_every_entry_is_lowercase_ascii_non_empty(self) -> None:
        for severity in render_report.SEVERITIES:
            with self.subTest(severity=severity):
                self.assertIsInstance(severity, str)
                self.assertEqual(severity, severity.lower())
                self.assertEqual(severity, severity.strip())
                self.assertTrue(severity.isascii())
                self.assertNotEqual(severity, "")

    def test_boundary_order_is_high_then_warn(self) -> None:
        self.assertEqual(list(render_report.SEVERITIES), ["high", "warn"])
        self.assertEqual(render_report.SEVERITIES.index("high"), 0)
        self.assertEqual(render_report.SEVERITIES.index("warn"), 1)

    def test_boundary_unknown_and_case_variant_severities_are_rejected(self) -> None:
        for sample in ("info", "medium", "critical", "note", "error", "HIGH", "Warn", "", " high"):
            with self.subTest(sample=sample):
                self.assertNotIn(sample, render_report.SEVERITIES)

    def test_non_boundary_plain_strings_do_not_membership_match(self) -> None:
        for sample in ("warning", "warn ", "highs", "low", "0", "1"):
            with self.subTest(sample=sample):
                self.assertNotIn(sample, render_report.SEVERITIES)

    def test_tuple_is_immutable_and_cannot_be_mutated_in_place(self) -> None:
        with self.assertRaises(AttributeError):
            render_report.SEVERITIES.append("info")  # type: ignore[attr-defined]


if __name__ == "__main__":
    unittest.main()

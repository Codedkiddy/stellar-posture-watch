#!/usr/bin/env python3
"""Boundary tests for render_report.SEVERITIES (issue #222).

SEVERITIES is the closed tuple of severities a report finding may carry. collect_findings()
and decode_state() both consult it, so adding, removing, reordering or recasing a member
would silently widen or narrow what the renderer accepts. These tests pin the exact tuple
and its membership boundaries. No production code changed: escaping and the hidden state
comment are untouched.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402


def _report_with_severity(severity: object) -> dict:
    return {
        "accounts": [
            {
                "snapshot": {"id": "GBQHXYDEJD6NEIUQ5NYDBVNTRCACJXMLO32JUQHBGO524NMVYOMIN5CP"},
                "findings": [
                    {
                        "severity": severity,
                        "fingerprint": "a" * 64,
                        "rule_id": "flag-drift",
                        "message": "drift",
                    }
                ],
            }
        ]
    }


class TestSeveritiesBoundary(unittest.TestCase):
    """Pin boundary and non-boundary membership for SEVERITIES."""

    def test_representative_exact_tuple_value_and_order(self) -> None:
        self.assertIsInstance(render_report.SEVERITIES, tuple)
        self.assertEqual(render_report.SEVERITIES, ("high", "warn"))
        self.assertEqual(len(render_report.SEVERITIES), 2)

    def test_boundary_first_and_last_members_are_accepted(self) -> None:
        first = render_report.SEVERITIES[0]
        last = render_report.SEVERITIES[-1]
        self.assertEqual(first, "high")
        self.assertEqual(last, "warn")
        self.assertIn(first, render_report.SEVERITIES)
        self.assertIn(last, render_report.SEVERITIES)
        self.assertEqual(render_report.SEVERITIES.count("high"), 1)
        self.assertEqual(render_report.SEVERITIES.count("warn"), 1)

    def test_boundary_non_member_values_are_rejected(self) -> None:
        samples = ["critical", "info", "medium", "low", "HIGH", "Warn", " high", "warn ", "", None]
        for value in samples:
            with self.subTest(value=value):
                self.assertNotIn(value, render_report.SEVERITIES)

    def test_boundary_members_are_accepted_by_collect_findings(self) -> None:
        for severity in render_report.SEVERITIES:
            with self.subTest(severity=severity):
                findings = render_report.collect_findings(
                    _report_with_severity(severity), Path("report.json")
                )
                self.assertEqual(len(findings), 1)
                self.assertEqual(findings[0]["severity"], severity)

    def test_boundary_non_members_are_refused_by_collect_findings(self) -> None:
        for severity in ("critical", "HIGH", " high", "", None):
            with (
                self.subTest(severity=severity),
                self.assertRaises(render_report.Refused),
            ):
                render_report.collect_findings(_report_with_severity(severity), Path("report.json"))

    def test_non_boundary_list_like_alternatives_are_not_the_constant(self) -> None:
        self.assertNotEqual(render_report.SEVERITIES, ["high", "warn"])
        self.assertNotEqual(render_report.SEVERITIES, {"high", "warn"})
        self.assertNotEqual(render_report.SEVERITIES, ("high", "warn", "info"))
        self.assertNotEqual(render_report.SEVERITIES, ("warn", "high"))


if __name__ == "__main__":
    unittest.main()

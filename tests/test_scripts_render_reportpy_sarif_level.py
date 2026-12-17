#!/usr/bin/env python3
"""Boundary tests for render_report.SARIF_LEVEL (issue #224).

SARIF_LEVEL maps Gauge severities to SARIF result levels; render_sarif() uses it for every
open finding and falls back to "note" for a missing key. These tests pin the exact mapping,
both boundary conversions directly and through render_sarif() on the captured high and warn
reports, and the non-member fallback. No production code changed: escaping and the hidden
state comment are untouched.
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
PIN = "da656733fff839d5cf20f795460f4365a7254257"


class TestSarifLevelBoundary(unittest.TestCase):
    """Pin boundary and non-boundary lookups for SARIF_LEVEL."""

    def test_representative_exact_mapping_and_key_order(self) -> None:
        self.assertIsInstance(render_report.SARIF_LEVEL, dict)
        self.assertEqual(render_report.SARIF_LEVEL, {"high": "error", "warn": "warning"})
        self.assertEqual(tuple(render_report.SARIF_LEVEL), ("high", "warn"))
        self.assertEqual(len(render_report.SARIF_LEVEL), 2)

    def test_boundary_members_map_to_sarif_levels(self) -> None:
        self.assertEqual(render_report.SARIF_LEVEL["high"], "error")
        self.assertEqual(render_report.SARIF_LEVEL["warn"], "warning")
        self.assertNotEqual(render_report.SARIF_LEVEL["high"], render_report.SARIF_LEVEL["warn"])
        for severity, level in render_report.SARIF_LEVEL.items():
            with self.subTest(severity=severity):
                self.assertNotEqual(level, severity)
                self.assertIn(level, ("error", "warning", "note", "none"))

    def test_boundary_keys_match_the_accepted_severities(self) -> None:
        self.assertEqual(tuple(render_report.SARIF_LEVEL), render_report.SEVERITIES)

    def test_boundary_unknown_values_raise_or_use_note_fallback(self) -> None:
        for value in ("critical", "info", "medium", "HIGH", "Warn", "", "high "):
            with self.subTest(value=value):
                self.assertNotIn(value, render_report.SARIF_LEVEL)
                with self.assertRaises(KeyError):
                    _ = render_report.SARIF_LEVEL[value]
                self.assertEqual(render_report.SARIF_LEVEL.get(value, "note"), "note")

    def test_boundary_render_sarif_maps_captured_high_report_to_error(self) -> None:
        report_path = FIXTURES / "report-findings.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        sarif = render_report.render_sarif(
            report, gauge_ref=PIN, gauge_repo="posture-sec/guage", config=str(report_path)
        )
        results = sarif["runs"][0]["results"]  # type: ignore[index]
        self.assertTrue(results)
        self.assertEqual({result["level"] for result in results}, {"error"})

    def test_boundary_render_sarif_maps_captured_warn_report_to_warning(self) -> None:
        report_path = FIXTURES / "report-warn.json"
        report = json.loads(report_path.read_text(encoding="utf-8"))
        sarif = render_report.render_sarif(
            report, gauge_ref=PIN, gauge_repo="posture-sec/guage", config=str(report_path)
        )
        results = sarif["runs"][0]["results"]  # type: ignore[index]
        self.assertTrue(results)
        self.assertEqual({result["level"] for result in results}, {"warning"})


if __name__ == "__main__":
    unittest.main()

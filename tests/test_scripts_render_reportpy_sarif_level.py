#!/usr/bin/env python3
"""Focused boundary tests for render_report.SARIF_LEVEL (issue #224).

SARIF_LEVEL maps each accepted severity name to the SARIF result level the renderer
emits, and sarif_rows() falls back to "note" for anything not in the mapping. A
changed or missing entry would change the SARIF output level for a finding without
touching the rest of the body. These tests pin the exact mapping and its boundaries
using the standard library only and no network.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402


class TestSarifLevelBoundary(unittest.TestCase):
    """Pin boundary and non-boundary lookups for SARIF_LEVEL."""

    def test_exact_mapping_and_type(self) -> None:
        value = render_report.SARIF_LEVEL
        self.assertIsInstance(value, dict)
        self.assertEqual(value, {"high": "error", "warn": "warning"})
        self.assertEqual(set(value.keys()), {"high", "warn"})

    def test_boundary_high_maps_to_error(self) -> None:
        self.assertEqual(render_report.SARIF_LEVEL["high"], "error")
        self.assertIsInstance(render_report.SARIF_LEVEL["high"], str)

    def test_boundary_warn_maps_to_warning(self) -> None:
        self.assertEqual(render_report.SARIF_LEVEL["warn"], "warning")
        self.assertIsInstance(render_report.SARIF_LEVEL["warn"], str)

    def test_boundary_keys_match_severities_constant(self) -> None:
        self.assertEqual(tuple(render_report.SARIF_LEVEL.keys()), render_report.SEVERITIES)

    def test_boundary_values_are_distinct_sarif_levels(self) -> None:
        values = list(render_report.SARIF_LEVEL.values())
        self.assertEqual(len(set(values)), len(values))
        for level in values:
            with self.subTest(level=level):
                self.assertIn(level, {"error", "warning", "note", "none"})
                self.assertEqual(level, level.lower())
                self.assertEqual(level, level.strip())

    def test_boundary_unknown_severities_are_not_mapped(self) -> None:
        for sample in ("info", "medium", "critical", "HIGH", "Warn", ""):
            with self.subTest(sample=sample):
                self.assertNotIn(sample, render_report.SARIF_LEVEL)

    def test_non_boundary_lookup_misses_raise_key_error_or_default_to_note(self) -> None:
        with self.assertRaises(KeyError):
            render_report.SARIF_LEVEL["low"]
        self.assertEqual(render_report.SARIF_LEVEL.get("low", "note"), "note")
        self.assertIsNone(render_report.SARIF_LEVEL.get("error"))


if __name__ == "__main__":
    unittest.main()

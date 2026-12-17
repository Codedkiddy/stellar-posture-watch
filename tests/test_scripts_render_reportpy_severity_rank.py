#!/usr/bin/env python3
"""Focused boundary tests for render_report.SEVERITY_RANK (issue #223).

SEVERITY_RANK maps each accepted severity name to its sort rank so findings render
high before warn. The mapping is the key the renderer sorts on, so a changed rank,
a missing key or a non-int value would silently reorder the tracking issue table or
raise KeyError mid-render. These tests pin the exact mapping and its boundaries using
the standard library only and no network.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402


class TestSeverityRankBoundary(unittest.TestCase):
    """Pin boundary and non-boundary lookups for SEVERITY_RANK."""

    def test_exact_mapping_and_type(self) -> None:
        value = render_report.SEVERITY_RANK
        self.assertIsInstance(value, dict)
        self.assertEqual(value, {"high": 0, "warn": 1})
        self.assertEqual(set(value.keys()), {"high", "warn"})

    def test_boundary_lowest_rank_is_high_zero(self) -> None:
        self.assertEqual(render_report.SEVERITY_RANK["high"], 0)
        self.assertIs(type(render_report.SEVERITY_RANK["high"]), int)

    def test_boundary_highest_rank_is_warn_one(self) -> None:
        self.assertEqual(render_report.SEVERITY_RANK["warn"], 1)
        self.assertIs(type(render_report.SEVERITY_RANK["warn"]), int)

    def test_boundary_ranks_are_unique_consecutive_ints_from_zero(self) -> None:
        ranks = list(render_report.SEVERITY_RANK.values())
        self.assertEqual(ranks, [0, 1])
        self.assertEqual(sorted(ranks), list(range(len(render_report.SEVERITY_RANK))))
        self.assertEqual(len(set(ranks)), len(ranks))

    def test_boundary_high_sorts_before_warn(self) -> None:
        ordered = sorted(["warn", "high"], key=render_report.SEVERITY_RANK.__getitem__)
        self.assertEqual(ordered, ["high", "warn"])
        by_lambda = sorted(["warn", "high"], key=lambda s: render_report.SEVERITY_RANK[s])
        self.assertEqual(by_lambda, ordered)

    def test_boundary_keys_match_severities_constant(self) -> None:
        self.assertEqual(tuple(render_report.SEVERITY_RANK.keys()), render_report.SEVERITIES)

    def test_boundary_unknown_severities_raise_key_error(self) -> None:
        for sample in ("info", "medium", "critical", "HIGH", "Warn", ""):
            with self.subTest(sample=sample), self.assertRaises(KeyError):
                render_report.SEVERITY_RANK[sample]

    def test_non_boundary_lookup_does_not_fall_back_to_default(self) -> None:
        self.assertIsNone(render_report.SEVERITY_RANK.get("warning"))
        self.assertEqual(render_report.SEVERITY_RANK.get("warning", -1), -1)


if __name__ == "__main__":
    unittest.main()

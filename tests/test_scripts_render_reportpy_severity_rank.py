#!/usr/bin/env python3
"""Boundary tests for render_report.SEVERITY_RANK (issue #223).

SEVERITY_RANK maps each accepted severity to its sort position; sort_findings() uses it as
the first key, so a changed rank or an added key changes the order of finding rows. These
tests pin the exact mapping, its zero and one rank boundaries, the refusal of
representative non-members, and the ordering it produces through sort_findings(). No
production code changed: escaping and the hidden state comment are untouched.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # type: ignore[import-not-found]  # noqa: E402


def _finding(severity: str, rule: str, account: str, fingerprint: str) -> dict:
    return {
        "account": account,
        "fingerprint": fingerprint,
        "message": "drift",
        "rule": rule,
        "severity": severity,
    }


class TestSeverityRankBoundary(unittest.TestCase):
    """Pin boundary and non-boundary lookups for SEVERITY_RANK."""

    def test_representative_exact_mapping_and_key_order(self) -> None:
        self.assertIsInstance(render_report.SEVERITY_RANK, dict)
        self.assertEqual(render_report.SEVERITY_RANK, {"high": 0, "warn": 1})
        self.assertEqual(tuple(render_report.SEVERITY_RANK), ("high", "warn"))
        self.assertEqual(len(render_report.SEVERITY_RANK), 2)

    def test_boundary_rank_values_zero_and_one(self) -> None:
        self.assertEqual(render_report.SEVERITY_RANK["high"], 0)
        self.assertEqual(render_report.SEVERITY_RANK["warn"], 1)
        self.assertIsInstance(render_report.SEVERITY_RANK["high"], int)
        self.assertIsInstance(render_report.SEVERITY_RANK["warn"], int)
        self.assertEqual(min(render_report.SEVERITY_RANK.values()), 0)
        self.assertEqual(max(render_report.SEVERITY_RANK.values()), 1)
        self.assertLess(render_report.SEVERITY_RANK["high"], render_report.SEVERITY_RANK["warn"])

    def test_boundary_keys_match_the_accepted_severities(self) -> None:
        self.assertEqual(tuple(render_report.SEVERITY_RANK), render_report.SEVERITIES)
        ordered = sorted(
            render_report.SEVERITY_RANK, key=lambda severity: render_report.SEVERITY_RANK[severity]
        )
        self.assertEqual(tuple(ordered), render_report.SEVERITIES)

    def test_boundary_unknown_values_raise_or_fall_back(self) -> None:
        for value in ("critical", "info", "medium", "HIGH", "Warn", "", "high "):
            with self.subTest(value=value):
                self.assertNotIn(value, render_report.SEVERITY_RANK)
                with self.assertRaises(KeyError):
                    _ = render_report.SEVERITY_RANK[value]
                self.assertIsNone(render_report.SEVERITY_RANK.get(value))
                self.assertEqual(render_report.SEVERITY_RANK.get(value, 99), 99)

    def test_non_boundary_sort_findings_orders_high_before_warn_by_rank(self) -> None:
        warn_first_rule = _finding("warn", "aaa-rule", "GACC", "a" * 64)
        warn_last_rule = _finding("warn", "zzz-rule", "GAAA", "f" * 64)
        high = _finding("high", "zzz-rule", "GZZZ", "0" * 64)
        ordered = render_report.sort_findings([warn_first_rule, warn_last_rule, high])
        self.assertEqual([finding["severity"] for finding in ordered], ["high", "warn", "warn"])

    def test_boundary_same_rank_falls_through_to_rule_account_fingerprint(self) -> None:
        by_rule = _finding("high", "bbb", "GAAA", "a" * 64)
        by_account = _finding("high", "aaa", "GBBB", "a" * 64)
        by_fingerprint = _finding("high", "aaa", "GAAA", "b" * 64)
        first = _finding("high", "aaa", "GAAA", "a" * 64)
        ordered = render_report.sort_findings([by_rule, by_account, by_fingerprint, first])
        self.assertEqual(
            [(finding["rule"], finding["account"], finding["fingerprint"]) for finding in ordered],
            [
                ("aaa", "GAAA", "a" * 64),
                ("aaa", "GAAA", "b" * 64),
                ("aaa", "GBBB", "a" * 64),
                ("bbb", "GAAA", "a" * 64),
            ],
        )


if __name__ == "__main__":
    unittest.main()

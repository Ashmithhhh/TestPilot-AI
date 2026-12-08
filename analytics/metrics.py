"""Execution KPI and module-level metrics calculation."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd


def compute_run_kpis(
    run_summary: Dict[str, Any],
    bugs: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Compute top-level KPI metrics from a test run and its associated bugs."""
    total = int(run_summary.get("total_tests", 0))
    passed = int(run_summary.get("passed", 0))
    failed = int(run_summary.get("failed", 0)) + int(run_summary.get("errors", 0))
    skipped = int(run_summary.get("skipped", 0))
    pass_rate = round((passed / total) * 100.0, 2) if total > 0 else 0.0
    duration_sec = float(run_summary.get("duration_sec", 0.0))

    confirmed_defects = sum(1 for b in bugs if b.get("is_confirmed_app_defect"))
    return {
        "total_tests": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "pass_rate": pass_rate,
        "duration_sec": round(duration_sec, 2),
        "total_defects": len(bugs),
        "confirmed_defects": confirmed_defects,
    }


def compute_module_breakdown(test_results: List[Dict[str, Any]]) -> pd.DataFrame:
    """Aggregate pass/fail/duration metrics per test module."""
    if not test_results:
        return pd.DataFrame(
            columns=["module", "total", "passed", "failed", "skipped", "pass_rate", "duration_sec"]
        )

    df = pd.DataFrame(test_results)
    df["is_passed"] = df["outcome"].eq("passed").astype(int)
    df["is_failed"] = df["outcome"].isin(["failed", "error"]).astype(int)
    df["is_skipped"] = df["outcome"].eq("skipped").astype(int)

    grouped = (
        df.groupby("module", as_index=False)
        .agg(
            total=("test_id", "count"),
            passed=("is_passed", "sum"),
            failed=("is_failed", "sum"),
            skipped=("is_skipped", "sum"),
            duration_sec=("duration_sec", "sum"),
        )
        .sort_values("module")
    )
    grouped["pass_rate"] = (
        (grouped["passed"] / grouped["total"].where(grouped["total"] > 0, 1)) * 100.0
    ).round(2)
    grouped["duration_sec"] = grouped["duration_sec"].round(2)
    return grouped


def compute_bug_distributions(bugs: List[Dict[str, Any]]) -> Dict[str, pd.DataFrame]:
    """Build severity, category, and priority summary DataFrames for charts."""
    if not bugs:
        empty = pd.DataFrame(columns=["label", "count"])
        return {"severity": empty, "category": empty, "priority": empty}

    df = pd.DataFrame(bugs)
    return {
        "severity": (
            df["severity"].value_counts().rename_axis("label").reset_index(name="count")
        ),
        "category": (
            df["category"].value_counts().rename_axis("label").reset_index(name="count")
        ),
        "priority": (
            df["priority"].value_counts().rename_axis("label").reset_index(name="count")
        ),
    }

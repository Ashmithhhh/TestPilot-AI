"""Regression comparison and historical trend analytics."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

import pandas as pd


@dataclass(frozen=True)
class RegressionDiff:
    """Comparison between a current test run and a baseline (previous) test run."""

    current_run_id: str
    previous_run_id: str
    newly_failing: List[Dict[str, Any]]
    fixed_tests: List[Dict[str, Any]]
    persistent_failures: List[Dict[str, Any]]
    new_tests: List[Dict[str, Any]]
    pass_rate_delta: float
    duration_delta_sec: float


def compare_runs(
    current_run: Dict[str, Any],
    current_results: List[Dict[str, Any]],
    previous_run: Dict[str, Any],
    previous_results: List[Dict[str, Any]],
) -> RegressionDiff:
    """Compare two execution runs to identify regressions and fixes."""
    prev_map = {r["test_id"]: r for r in previous_results}
    curr_map = {r["test_id"]: r for r in current_results}

    newly_failing: List[Dict[str, Any]] = []
    fixed_tests: List[Dict[str, Any]] = []
    persistent_failures: List[Dict[str, Any]] = []
    new_tests: List[Dict[str, Any]] = []

    fail_states = {"failed", "error"}

    for test_id, curr in curr_map.items():
        curr_outcome = curr["outcome"]
        prev = prev_map.get(test_id)
        if prev is None:
            new_tests.append(curr)
            if curr_outcome in fail_states:
                newly_failing.append(curr)
            continue

        prev_outcome = prev["outcome"]
        if prev_outcome == "passed" and curr_outcome in fail_states:
            newly_failing.append(curr)
        elif prev_outcome in fail_states and curr_outcome == "passed":
            fixed_tests.append(curr)
        elif prev_outcome in fail_states and curr_outcome in fail_states:
            persistent_failures.append(curr)

    pass_rate_delta = round(
        float(current_run.get("pass_rate", 0.0)) - float(previous_run.get("pass_rate", 0.0)),
        2,
    )
    duration_delta_sec = round(
        float(current_run.get("duration_sec", 0.0))
        - float(previous_run.get("duration_sec", 0.0)),
        2,
    )

    return RegressionDiff(
        current_run_id=current_run["run_id"],
        previous_run_id=previous_run["run_id"],
        newly_failing=newly_failing,
        fixed_tests=fixed_tests,
        persistent_failures=persistent_failures,
        new_tests=new_tests,
        pass_rate_delta=pass_rate_delta,
        duration_delta_sec=duration_delta_sec,
    )


def build_historical_trends(runs: List[Dict[str, Any]]) -> pd.DataFrame:
    """Convert historical runs into a chronologically ordered trend DataFrame."""
    if not runs:
        return pd.DataFrame(
            columns=[
                "run_id",
                "timestamp",
                "pass_rate",
                "duration_sec",
                "passed",
                "failed",
                "total_tests",
                "total_bugs",
            ]
        )
    df = pd.DataFrame(runs)
    df["timestamp_dt"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.sort_values("timestamp_dt", ascending=True).reset_index(drop=True)
    return df

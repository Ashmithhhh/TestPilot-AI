"""Regression Analysis view comparing consecutive and historical test runs."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import streamlit as st

from analytics.storage import HistoryStorage
from analytics.trends import build_historical_trends, compare_runs

_PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(19,31,56,0.55)",
    font=dict(color="#e2e8f0"),
    margin=dict(l=20, r=20, t=40, b=20),
)


def render_regression_analysis(
    storage: HistoryStorage,
    all_runs: List[Dict[str, Any]],
) -> None:
    """Render historical pass rate trends and run-to-run regression diffs."""
    st.subheader("Regression Analysis")

    trends_df = build_historical_trends(all_runs)
    if not trends_df.empty:
        fig_pass = px.area(
            trends_df,
            x="run_id",
            y="pass_rate",
            markers=True,
            title="Historical Pass Rate (%)",
        )
        fig_pass.update_traces(line=dict(color="#3b82f6", width=3), fillcolor="rgba(59,130,246,0.18)")
        fig_pass.update_layout(**_PLOTLY_LAYOUT, yaxis=dict(range=[0, 105]), xaxis_title="Run ID", yaxis_title="Pass %")
        st.plotly_chart(fig_pass, width="stretch")

    if len(all_runs) < 2:
        st.info("At least two historical test runs are required to compute a regression diff.")
        return

    run_ids = [r["run_id"] for r in all_runs]
    c1, c2 = st.columns(2)
    with c1:
        current_id = st.selectbox("Current Run", run_ids, index=0)
    with c2:
        baseline_id = st.selectbox("Baseline (Previous) Run", run_ids, index=1)

    current_run = storage.get_run(current_id)
    baseline_run = storage.get_run(baseline_id)
    if not current_run or not baseline_run:
        st.warning("Unable to load selected run records.")
        return

    diff = compare_runs(
        current_run=current_run,
        current_results=storage.get_run_test_results(current_id),
        previous_run=baseline_run,
        previous_results=storage.get_run_test_results(baseline_id),
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Newly Failing Tests", len(diff.newly_failing))
    m2.metric("Fixed Tests", len(diff.fixed_tests))
    m3.metric("Persistent Failures", len(diff.persistent_failures))
    m4.metric("Pass Rate Delta", f"{diff.pass_rate_delta:+.2f}%", delta=f"{diff.duration_delta_sec:+.2f}s duration")

    tab_new, tab_fixed, tab_pers = st.tabs(
        ["Newly Failing", "Fixed Tests", "Persistent Failures"]
    )
    with tab_new:
        if diff.newly_failing:
            st.dataframe(pd.DataFrame(diff.newly_failing), width="stretch", hide_index=True)
        else:
            st.success("No newly failing tests detected compared to baseline.")
    with tab_fixed:
        if diff.fixed_tests:
            st.dataframe(pd.DataFrame(diff.fixed_tests), width="stretch", hide_index=True)
        else:
            st.info("No previously failing tests transitioned to passing.")
    with tab_pers:
        if diff.persistent_failures:
            st.dataframe(pd.DataFrame(diff.persistent_failures), width="stretch", hide_index=True)
        else:
            st.info("No persistent failures across both runs.")

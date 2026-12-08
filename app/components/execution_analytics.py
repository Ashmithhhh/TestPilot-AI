"""Execution Analytics view with Plotly visualizations."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analytics.metrics import compute_module_breakdown
from analytics.trends import build_historical_trends

_PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(19,31,56,0.55)",
    font=dict(color="#e2e8f0"),
    margin=dict(l=20, r=20, t=42, b=20),
)


def render_execution_analytics(
    run_summary: Dict[str, Any],
    test_results: List[Dict[str, Any]],
    all_runs: List[Dict[str, Any]],
) -> None:
    """Render pass/fail distribution, duration metrics, trends, and module charts."""
    st.subheader("Execution Analytics")

    if not test_results:
        st.info("No test execution data available yet.")
        return

    col1, col2 = st.columns(2)

    with col1:
        passed = int(run_summary.get("passed", 0))
        failed = int(run_summary.get("failed", 0)) + int(run_summary.get("errors", 0))
        skipped = int(run_summary.get("skipped", 0))

        fig_dist = go.Figure(
            data=[
                go.Pie(
                    labels=["Passed", "Failed/Error", "Skipped"],
                    values=[passed, failed, skipped],
                    hole=0.58,
                    marker=dict(colors=["#10b981", "#ef4444", "#f59e0b"]),
                    textinfo="label+percent",
                )
            ]
        )
        fig_dist.update_layout(title="Pass / Fail Distribution", **_PLOTLY_LAYOUT)
        st.plotly_chart(fig_dist, width="stretch")

    with col2:
        mod_df = compute_module_breakdown(test_results)
        fig_mod = px.bar(
            mod_df,
            x="module",
            y=["passed", "failed", "skipped"],
            title="Module-wise Test Results",
            barmode="stack",
            color_discrete_map={
                "passed": "#10b981",
                "failed": "#ef4444",
                "skipped": "#f59e0b",
            },
        )
        fig_mod.update_layout(**_PLOTLY_LAYOUT, xaxis_title="", yaxis_title="Test Count")
        st.plotly_chart(fig_mod, width="stretch")

    col3, col4 = st.columns(2)

    with col3:
        df_dur = pd.DataFrame(test_results).sort_values("duration_sec", ascending=False).head(15)
        fig_dur = px.bar(
            df_dur,
            x="duration_sec",
            y="test_name",
            orientation="h",
            color="outcome",
            title="Top 15 Test Execution Durations (s)",
            color_discrete_map={
                "passed": "#3b82f6",
                "failed": "#ef4444",
                "error": "#ef4444",
                "skipped": "#f59e0b",
            },
        )
        fig_dur.update_layout(
            **_PLOTLY_LAYOUT,
            yaxis=dict(autorange="reversed"),
            xaxis_title="Seconds",
            yaxis_title="",
        )
        st.plotly_chart(fig_dur, width="stretch")

    with col4:
        trends_df = build_historical_trends(all_runs)
        if len(trends_df) >= 1:
            fig_trend = px.line(
                trends_df,
                x="run_id",
                y="duration_sec",
                markers=True,
                title="Suite Execution Duration Trend",
            )
            fig_trend.update_traces(line=dict(color="#8b5cf6", width=3))
            fig_trend.update_layout(**_PLOTLY_LAYOUT, xaxis_title="Run ID", yaxis_title="Seconds")
            st.plotly_chart(fig_trend, width="stretch")
        else:
            st.info("Run more test executions to visualize performance trends.")

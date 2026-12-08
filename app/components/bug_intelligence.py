"""Bug Intelligence view: defect distributions, screenshot evidence, and AI insights."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import streamlit as st

from ai_analysis.analyzer import AIAnalyzer
from analytics.metrics import compute_bug_distributions

_PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(19,31,56,0.55)",
    font=dict(color="#e2e8f0"),
    margin=dict(l=20, r=20, t=40, b=20),
)


def render_bug_intelligence(
    bugs: List[Dict[str, Any]],
    ai_analyses: List[Dict[str, Any]],
) -> None:
    """Render defect analytics, screenshot evidence viewer, and AI root-cause analysis."""
    st.subheader("Bug Intelligence & Evidence")

    if not bugs:
        st.success(
            "Zero defects detected in the selected run. "
            "Tip: Run against 'problem_user' in Test Management to observe live UI defect capture."
        )
        return

    dists = compute_bug_distributions(bugs)
    c1, c2, c3 = st.columns(3)

    with c1:
        fig_sev = px.bar(
            dists["severity"],
            x="label",
            y="count",
            title="Bugs by Severity",
            color="label",
            color_discrete_map={
                "Critical": "#ef4444",
                "High": "#f97316",
                "Medium": "#f59e0b",
                "Low": "#3b82f6",
            },
        )
        fig_sev.update_layout(**_PLOTLY_LAYOUT, showlegend=False, xaxis_title="", yaxis_title="Count")
        st.plotly_chart(fig_sev, width="stretch")

    with c2:
        fig_cat = px.pie(
            dists["category"],
            names="label",
            values="count",
            hole=0.45,
            title="Bugs by Category",
            color_discrete_sequence=["#3b82f6", "#8b5cf6", "#22d3ee", "#f59e0b", "#ef4444"],
        )
        fig_cat.update_layout(**_PLOTLY_LAYOUT)
        st.plotly_chart(fig_cat, width="stretch")

    with c3:
        fig_pri = px.bar(
            dists["priority"],
            x="label",
            y="count",
            title="Priority Distribution",
            color="label",
            color_discrete_map={"P0": "#ef4444", "P1": "#f97316", "P2": "#f59e0b", "P3": "#60a5fa"},
        )
        fig_pri.update_layout(**_PLOTLY_LAYOUT, showlegend=False, xaxis_title="", yaxis_title="Count")
        st.plotly_chart(fig_pri, width="stretch")

    st.markdown("#### Detected Defects")
    bug_df = pd.DataFrame(bugs)[
        [
            "bug_id",
            "test_case_id",
            "title",
            "category",
            "severity",
            "priority",
            "triage_status",
            "browser_info",
            "timestamp",
        ]
    ]
    st.dataframe(bug_df, width="stretch", hide_index=True)

    # Interactive Defect & Screenshot Inspector + AI Failure Analysis
    st.markdown("#### Defect Inspector & Screenshot Evidence")
    bug_options = {f"{b['bug_id']} — {b['title']}": b for b in bugs}
    selected_label = st.selectbox("Select defect to inspect", list(bug_options.keys()))
    selected_bug = bug_options[selected_label]

    left, right = st.columns([1.15, 1])
    with left:
        st.markdown(f"**Bug ID:** `{selected_bug['bug_id']}`")
        st.markdown(
            f"**Category:** `{selected_bug['category']}` | "
            f"**Severity:** `{selected_bug['severity']}` | "
            f"**Priority:** `{selected_bug['priority']}`"
        )
        st.markdown(f"**Triage Status:** `{selected_bug['triage_status']}`")
        st.markdown(f"**Browser:** `{selected_bug['browser_info']}`")
        st.markdown(f"**Error:** `{selected_bug.get('error_message', '')}`")
        st.write(selected_bug.get("description", ""))

        # Matching AI Analysis
        matching_ai = next(
            (a for a in ai_analyses if a.get("bug_id") == selected_bug["bug_id"]),
            None,
        )
        if matching_ai:
            st.markdown("##### AI-Assisted Failure Analysis")
            st.markdown(
                f"<div class='tp-advisory-box'>"
                f"<strong>Cluster:</strong> {matching_ai['failure_cluster']} "
                f"(<em>Provider: {matching_ai['provider']}</em>)<br><br>"
                f"<strong>{matching_ai['likely_root_cause']}</strong><br><br>"
                f"<em>{matching_ai['disclaimer']}</em>"
                f"</div>",
                unsafe_allow_html=True,
            )
            st.markdown("**Suggested Debugging Steps:**")
            for idx, step in enumerate(matching_ai.get("debugging_steps", []), start=1):
                st.markdown(f"{idx}. {step}")

    with right:
        shot_path = selected_bug.get("screenshot_path")
        if shot_path and Path(shot_path).exists():
            st.image(shot_path, caption=f"Evidence: {Path(shot_path).name}", width="stretch")
        else:
            st.info("No screenshot file found on disk for this defect.")

    if ai_analyses:
        st.markdown("#### Similar Failure Clusters")
        clusters = AIAnalyzer.group_similar_failures(ai_analyses)
        st.dataframe(pd.DataFrame(clusters), width="stretch", hide_index=True)

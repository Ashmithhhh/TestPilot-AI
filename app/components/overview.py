"""Overview dashboard view showing KPIs and latest execution snapshot."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from analytics.metrics import compute_module_breakdown, compute_run_kpis


def _kpi_card(label: str, value: str, subtitle: str, accent: str = "#f1f5f9") -> str:
    return (
        "<div class='tp-kpi-card'>"
        f"<div class='tp-kpi-label'>{label}</div>"
        f"<div class='tp-kpi-value' style='color:{accent};'>{value}</div>"
        f"<div class='tp-kpi-sub'>{subtitle}</div>"
        "</div>"
    )


def render_overview(
    run_summary: Dict[str, Any],
    test_results: List[Dict[str, Any]],
    bugs: List[Dict[str, Any]],
) -> None:
    """Render the Overview KPI cards and run summary table."""
    st.subheader("Execution Overview")
    kpis = compute_run_kpis(run_summary, bugs)

    cols = st.columns(6)
    cards = [
        ("Total Tests", str(kpis["total_tests"]), "Executed cases", "#f8fafc"),
        ("Passed", str(kpis["passed"]), "Green assertions", "#10b981"),
        ("Failed", str(kpis["failed"]), "Failures & errors", "#ef4444" if kpis["failed"] else "#94a3b8"),
        ("Skipped", str(kpis["skipped"]), "Bypassed cases", "#f59e0b" if kpis["skipped"] else "#94a3b8"),
        ("Pass Rate", f"{kpis['pass_rate']:.1f}%", f"Duration: {kpis['duration_sec']}s", "#60a5fa"),
        ("Detected Defects", str(kpis["total_defects"]), f"{kpis['confirmed_defects']} confirmed app bugs", "#a78bfa"),
    ]
    for col, (label, val, sub, color) in zip(cols, cards):
        col.markdown(_kpi_card(label, val, sub, color), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    meta_col, mod_col = st.columns([1, 2])

    with meta_col:
        st.markdown("#### Run Metadata")
        st.json(
            {
                "run_id": run_summary.get("run_id"),
                "timestamp": run_summary.get("timestamp"),
                "target_url": run_summary.get("target_url"),
                "test_user": run_summary.get("test_user"),
                "browser": run_summary.get("browser"),
                "headless": run_summary.get("headless"),
                "status": run_summary.get("status"),
            }
        )

    with mod_col:
        st.markdown("#### Module Health Summary")
        mod_df = compute_module_breakdown(test_results)
        if mod_df.empty:
            st.info("No module execution records available for this run.")
        else:
            st.dataframe(mod_df, width="stretch", hide_index=True)

    st.markdown("#### Recent Test Case Results")
    if test_results:
        df = pd.DataFrame(test_results)[
            ["test_id", "module", "outcome", "duration_sec", "exception_type", "error_message"]
        ]
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("Execute a test suite in Test Management to populate live execution telemetry.")

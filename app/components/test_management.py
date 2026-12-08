"""Test Management view for test discovery, target configuration, and live execution."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd
import streamlit as st

from automation.execution_manager import ExecutionManager
from automation.test_discovery import group_tests_by_module
from utils.config import get_config
from utils.url_validator import UnauthorizedTargetError, validate_target_url


def render_test_management(
    target_url: str,
    headless: bool,
    timeout: int,
    test_user: str,
) -> None:
    """Render test module discovery, execution controls, and execution logs."""
    st.subheader("Test Management & Live Runner")

    grouped = group_tests_by_module("tests")
    if not grouped:
        st.warning("No pytest modules discovered under tests/.")
        return

    modules = list(grouped.keys())
    selected_modules = st.multiselect(
        "Select Test Modules to Execute",
        options=modules,
        default=modules,
    )

    col_run_sel, col_run_all = st.columns(2)
    run_selected = col_run_sel.button("Run Selected Modules", type="primary", width="stretch")
    run_all = col_run_all.button("Run Complete Regression Suite", width="stretch")

    if run_selected or run_all:
        targets = modules if run_all else selected_modules
        if not targets:
            st.error("Select at least one test module before starting execution.")
        else:
            try:
                safe_url = validate_target_url(target_url)
            except UnauthorizedTargetError as exc:
                st.error(f"Target URL blocked by authorization policy: {exc}")
                return

            with st.status("Running Selenium automation suite...", expanded=True) as status_box:
                st.write(f"Target URL: `{safe_url}` | User: `{test_user}` | Headless: `{headless}`")
                st.write(f"Modules: {', '.join(targets)}")
                result = ExecutionManager().execute_suite(
                    targets=targets,
                    base_url=safe_url,
                    headless=headless,
                    timeout=timeout,
                    test_user=test_user,
                )
                summary = result["run_summary"]
                status_box.update(
                    label=(
                        f"Completed {summary['run_id']}: "
                        f"{summary['passed']}/{summary['total_tests']} passed "
                        f"({summary['pass_rate']}%)"
                    ),
                    state="complete",
                )
            st.session_state["selected_run_id"] = summary["run_id"]
            st.success(f"Run `{summary['run_id']}` finished in {summary['duration_sec']}s.")
            st.rerun()

    st.markdown("#### Discovered Test Cases")
    rows: List[Dict[str, str]] = []
    for mod, items in grouped.items():
        for tc in items:
            rows.append(
                {
                    "Module": mod,
                    "Class": tc.test_class,
                    "Test Name": tc.test_name,
                    "Node ID": tc.node_id,
                }
            )
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    st.markdown("#### Recent Execution Logs")
    log_path = get_config().logs_dir / "testpilot.log"
    if Path(log_path).exists():
        lines = Path(log_path).read_text(encoding="utf-8", errors="replace").splitlines()
        st.code("\n".join(lines[-40:]), language="text")
    else:
        st.info("No execution logs written yet.")

"""Reports view allowing inspection and download of HTML, CSV, and JSON artifacts."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

import streamlit as st

from utils.config import get_config


def _download_block(label: str, path_str: str | None, mime: str, key: str) -> None:
    if path_str and Path(path_str).exists():
        path = Path(path_str)
        data = path.read_bytes()
        st.download_button(
            label=f"Download {label} ({path.name})",
            data=data,
            file_name=path.name,
            mime=mime,
            key=key,
            width="stretch",
        )
    else:
        st.caption(f"{label} not generated for this run.")


def render_reports_view(run_summary: Dict[str, Any]) -> None:
    """Render report download buttons and artifact directory listing."""
    st.subheader("Reports & Exports")

    run_id = run_summary.get("run_id", "")
    reports_dir = get_config().reports_dir

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _download_block(
            "Pytest HTML Report",
            run_summary.get("html_report_path"),
            "text/html",
            key=f"dl_html_{run_id}",
        )
    with c2:
        _download_block(
            "Execution JSON",
            run_summary.get("json_report_path"),
            "application/json",
            key=f"dl_json_{run_id}",
        )
    with c3:
        _download_block(
            "Execution CSV",
            run_summary.get("csv_report_path"),
            "text/csv",
            key=f"dl_csv_{run_id}",
        )
    with c4:
        bug_json = (reports_dir / f"bugs_{run_id}.json").as_posix()
        _download_block(
            "Bug Report JSON",
            bug_json,
            "application/json",
            key=f"dl_bug_{run_id}",
        )

    bug_csv = reports_dir / f"bugs_{run_id}.csv"
    if bug_csv.exists():
        st.download_button(
            label=f"Download Bug Report CSV ({bug_csv.name})",
            data=bug_csv.read_bytes(),
            file_name=bug_csv.name,
            mime="text/csv",
            key=f"dl_bug_csv_{run_id}",
        )

    json_path = run_summary.get("json_report_path")
    if json_path and Path(json_path).exists():
        with st.expander("Preview JSON Report Payload", expanded=False):
            st.code(Path(json_path).read_text(encoding="utf-8")[:6000], language="json")

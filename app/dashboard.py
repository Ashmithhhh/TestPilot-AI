"""TestPilot AI — Interactive QA Automation & Bug Intelligence Dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from analytics.storage import HistoryStorage
from app.components.bug_intelligence import render_bug_intelligence
from app.components.execution_analytics import render_execution_analytics
from app.components.overview import render_overview
from app.components.regression_analysis import render_regression_analysis
from app.components.reports_view import render_reports_view
from app.components.test_management import render_test_management
from utils.config import get_config


def _inject_theme_css() -> None:
    css_path = ROOT_DIR / "app" / "styles" / "theme.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def main() -> None:
    """Render the TestPilot AI Streamlit dashboard."""
    st.set_page_config(
        page_title="TestPilot AI | QA Automation & Bug Intelligence",
        page_icon="🛫",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    _inject_theme_css()

    cfg = get_config()
    storage = HistoryStorage()
    all_runs = storage.get_recent_runs(limit=50)

    # Sidebar Navigation & Runtime Configuration
    with st.sidebar:
        st.markdown("### 🛫 TestPilot AI")
        st.caption("Intelligent UI Testing & Bug Detection Platform")
        st.divider()

        section = st.radio(
            "Navigation",
            options=[
                "Overview",
                "Execution Analytics",
                "Bug Intelligence",
                "Regression Analysis",
                "Test Management",
                "Reports",
            ],
            index=0,
        )

        st.divider()
        st.markdown("#### Target & Browser Config")
        target_url = st.text_input(
            "Target Application URL",
            value=cfg.base_url,
            help=f"Authorized hosts: {', '.join(cfg.allowed_domains)}",
        )
        test_user = st.selectbox(
            "Test Persona",
            options=[
                cfg.credentials.standard_user,
                cfg.credentials.problem_user,
            ],
            index=0,
            help="Use 'problem_user' to exercise live UI/functional bug detection on SauceDemo.",
        )
        headless = st.toggle("Headless Chrome", value=cfg.browser.headless)
        timeout = st.slider("Explicit Timeout (s)", min_value=3, max_value=30, value=cfg.browser.explicit_timeout)

        if all_runs:
            st.divider()
            run_ids = [r["run_id"] for r in all_runs]
            default_idx = 0
            if "selected_run_id" in st.session_state and st.session_state["selected_run_id"] in run_ids:
                default_idx = run_ids.index(st.session_state["selected_run_id"])
            selected_run_id = st.selectbox("Inspect Execution Run", options=run_ids, index=default_idx)
        else:
            selected_run_id = None

    # Hero Header
    st.markdown(
        "<div class='tp-hero'>"
        "<div class='tp-hero-title'>TestPilot AI — QA Automation & Bug Intelligence</div>"
        "<div class='tp-hero-subtitle'>"
        "Selenium WebDriver Engine · Page Object Model · Defect Classifier · Regression History · Advisory AI Diagnostics"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    if selected_run_id:
        run_summary = storage.get_run(selected_run_id) or {}
        test_results = storage.get_run_test_results(selected_run_id)
        bugs = storage.get_run_bugs(selected_run_id)
        ai_analyses = storage.get_run_ai_analyses(selected_run_id)
    else:
        run_summary = {
            "run_id": "No executions yet",
            "timestamp": "-",
            "target_url": target_url,
            "test_user": test_user,
            "browser": cfg.browser.browser,
            "headless": headless,
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "errors": 0,
            "pass_rate": 0.0,
            "duration_sec": 0.0,
            "status": "IDLE",
        }
        test_results = []
        bugs = []
        ai_analyses = []

    if section == "Overview":
        render_overview(run_summary, test_results, bugs)
    elif section == "Execution Analytics":
        render_execution_analytics(run_summary, test_results, all_runs)
    elif section == "Bug Intelligence":
        render_bug_intelligence(bugs, ai_analyses)
    elif section == "Regression Analysis":
        render_regression_analysis(storage, all_runs)
    elif section == "Test Management":
        render_test_management(
            target_url=target_url,
            headless=headless,
            timeout=timeout,
            test_user=test_user,
        )
    elif section == "Reports":
        render_reports_view(run_summary)


if __name__ == "__main__":
    main()

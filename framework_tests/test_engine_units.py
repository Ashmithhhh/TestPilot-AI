"""Unit tests for TestPilot AI Bug Engine, Regression Comparison, Storage, and AI Analysis."""

from __future__ import annotations

from pathlib import Path

from ai_analysis.analyzer import AIAnalyzer
from analytics.storage import HistoryStorage
from analytics.trends import compare_runs
from bug_engine.bug_reporter import BugReporter
from bug_engine.detector import BugDetector
from bug_engine.models import FailureContext


def test_classifier_distinguishes_confirmed_defects_from_infra_errors() -> None:
    detector = BugDetector()

    ui_failure = FailureContext(
        run_id="RUN_1",
        test_id="tests/test_ui_validation.py::TestUIValidation::test_ui_all_product_images_loaded_and_unique",
        test_name="test_ui_all_product_images_loaded_and_unique",
        module="tests/test_ui_validation.py",
        status="failed",
        phase="call",
        exception_type="AssertionError",
        error_message="AssertionError: Duplicate product image resources detected",
        traceback_text="assert 1 == 6",
        duration_sec=2.5,
        browser_info="chrome 131",
        timestamp="2026-12-08T10:00:00Z",
        screenshot_path="screenshots/sample.png",
    )
    infra_failure = FailureContext(
        run_id="RUN_1",
        test_id="tests/test_login.py::TestLogin::test_login_valid_standard_user",
        test_name="test_login_valid_standard_user",
        module="tests/test_login.py",
        status="error",
        phase="setup",
        exception_type="WebDriverException",
        error_message="SessionNotCreatedException: browser failed to start",
        traceback_text="WebDriverException",
        duration_sec=0.8,
        browser_info="chrome",
        timestamp="2026-12-08T10:00:01Z",
    )
    timeout_failure = FailureContext(
        run_id="RUN_1",
        test_id="tests/test_checkout.py::TestCheckout::test_checkout_valid_order_completion",
        test_name="test_checkout_valid_order_completion",
        module="tests/test_checkout.py",
        status="failed",
        phase="call",
        exception_type="TimeoutException",
        error_message="TimeoutException: Timed out waiting for checkout-step-two.html",
        traceback_text="TimeoutException",
        duration_sec=10.2,
        browser_info="chrome 131",
        timestamp="2026-12-08T10:00:02Z",
    )

    bugs = detector.process_failures([ui_failure, infra_failure, timeout_failure])
    assert bugs[0].category == "UI Bug"
    assert bugs[0].is_confirmed_app_defect is True
    assert bugs[0].severity == "Medium"

    assert bugs[1].category == "Automation/Infrastructure Error"
    assert bugs[1].is_confirmed_app_defect is False
    assert bugs[1].priority == "P3"

    assert bugs[2].category == "Timeout Error"
    assert bugs[2].is_confirmed_app_defect is False
    assert bugs[2].triage_status == "Needs Triage (Timeout/Flaky)"


def test_storage_regression_comparison_and_ai_analyzer(tmp_path: Path) -> None:
    db_path = tmp_path / "test_history.db"
    storage = HistoryStorage(db_path=db_path)
    detector = BugDetector()
    reporter = BugReporter(reports_dir=tmp_path)
    analyzer = AIAnalyzer()

    fail_ctx = FailureContext(
        run_id="RUN_A",
        test_id="tests/test_cart.py::TestCart::test_cart_displays_correct_item_count",
        test_name="test_cart_displays_correct_item_count",
        module="tests/test_cart.py",
        status="failed",
        phase="call",
        exception_type="AssertionError",
        error_message="AssertionError: assert 1 == 2",
        traceback_text="assert 1 == 2",
        duration_sec=1.9,
        browser_info="chrome",
        timestamp="2026-12-08T10:00:00Z",
    )
    bugs_a = detector.process_failures([fail_ctx])
    ai_a = [a.to_dict() for a in analyzer.analyze_batch(bugs_a)]
    assert "does not confirm" in ai_a[0]["disclaimer"].lower()
    assert ai_a[0]["provider"] == "rule-based"

    json_p = reporter.save_json(bugs_a, "RUN_A")
    csv_p = reporter.save_csv(bugs_a, "RUN_A")
    assert json_p.exists() and csv_p.exists()

    run_a = {
        "run_id": "RUN_A",
        "timestamp": "2026-12-08T10:00:00Z",
        "target_url": "https://www.saucedemo.com/",
        "test_user": "problem_user",
        "selected_modules": ["tests/test_cart.py"],
        "browser": "chrome",
        "headless": True,
        "total_tests": 2,
        "passed": 1,
        "failed": 1,
        "skipped": 0,
        "errors": 0,
        "pass_rate": 50.0,
        "duration_sec": 4.0,
        "status": "COMPLETED",
    }
    results_a = [
        {
            "test_id": "tests/test_cart.py::TestCart::test_cart_displays_correct_item_count",
            "module": "tests/test_cart.py",
            "test_name": "test_cart_displays_correct_item_count",
            "outcome": "failed",
            "duration_sec": 1.9,
        },
        {
            "test_id": "tests/test_cart.py::TestCart::test_cart_empty_state_validation",
            "module": "tests/test_cart.py",
            "test_name": "test_cart_empty_state_validation",
            "outcome": "passed",
            "duration_sec": 2.1,
        },
    ]
    storage.save_run(run_a, results_a, bugs_a, ai_a)

    run_b = {
        **run_a,
        "run_id": "RUN_B",
        "timestamp": "2026-12-08T10:05:00Z",
        "test_user": "standard_user",
        "passed": 2,
        "failed": 0,
        "pass_rate": 100.0,
        "duration_sec": 3.5,
    }
    results_b = [
        {
            "test_id": "tests/test_cart.py::TestCart::test_cart_displays_correct_item_count",
            "module": "tests/test_cart.py",
            "test_name": "test_cart_displays_correct_item_count",
            "outcome": "passed",
            "duration_sec": 1.6,
        },
        {
            "test_id": "tests/test_cart.py::TestCart::test_cart_empty_state_validation",
            "module": "tests/test_cart.py",
            "test_name": "test_cart_empty_state_validation",
            "outcome": "passed",
            "duration_sec": 1.9,
        },
    ]
    storage.save_run(run_b, results_b, [], [])

    diff = compare_runs(run_b, results_b, run_a, results_a)
    assert len(diff.fixed_tests) == 1
    assert len(diff.newly_failing) == 0
    assert diff.pass_rate_delta == 50.0
    assert len(storage.get_recent_runs()) == 2
    assert len(storage.get_run_ai_analyses("RUN_A")) == 1

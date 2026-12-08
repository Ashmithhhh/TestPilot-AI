"""Pytest configuration, fixtures, screenshot hooks, and structured result collector."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Generator, List

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from automation.driver_factory import DriverFactory
from utils.config import BrowserConfig, get_config
from utils.logger import get_logger
from utils.screenshot import capture_screenshot
from utils.url_validator import validate_target_url

logger = get_logger("conftest")


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register CLI options for configurable browser and target URL execution."""
    parser.addoption(
        "--base-url",
        action="store",
        default=None,
        help="Target application URL (must match authorized domains).",
    )
    parser.addoption(
        "--headless",
        action="store",
        default=None,
        choices=["true", "false"],
        help="Run Chrome in headless mode (true/false).",
    )
    parser.addoption(
        "--timeout",
        action="store",
        type=int,
        default=None,
        help="Explicit WebDriverWait timeout in seconds.",
    )
    parser.addoption(
        "--test-user",
        action="store",
        default=None,
        help="Username for authenticated test fixtures (defaults to SAUCEDEMO_STANDARD_USER).",
    )


def pytest_configure(config: pytest.Config) -> None:
    """Initialize per-session raw test telemetry store."""
    config._testpilot_records = {}  # type: ignore[attr-defined]


@pytest.fixture(scope="session")
def app_config():
    """Return initialized TestPilot AI configuration."""
    return get_config()


@pytest.fixture(scope="session")
def base_url(request: pytest.FixtureRequest, app_config) -> str:
    """Resolve and validate the target application base URL."""
    cli_url = request.config.getoption("--base-url")
    raw_url = cli_url or os.getenv("TESTPILOT_BASE_URL") or app_config.base_url
    return validate_target_url(raw_url, app_config.allowed_domains)


@pytest.fixture(scope="session")
def browser_config(request: pytest.FixtureRequest, app_config) -> BrowserConfig:
    """Resolve effective browser configuration from CLI options and environment."""
    headless_opt = request.config.getoption("--headless")
    timeout_opt = request.config.getoption("--timeout")

    base_cfg = app_config.browser
    headless = (
        base_cfg.headless
        if headless_opt is None
        else headless_opt.lower() == "true"
    )
    timeout = base_cfg.explicit_timeout if timeout_opt is None else timeout_opt

    return BrowserConfig(
        browser=base_cfg.browser,
        headless=headless,
        explicit_timeout=timeout,
        page_load_timeout=base_cfg.page_load_timeout,
        window_width=base_cfg.window_width,
        window_height=base_cfg.window_height,
    )


@pytest.fixture(scope="function")
def driver(
    request: pytest.FixtureRequest, browser_config: BrowserConfig
) -> Generator[WebDriver, None, None]:
    """Provide an isolated Chrome WebDriver instance per test with automatic failure screenshot."""
    web_driver = DriverFactory.create_driver(browser_config)
    info = DriverFactory.get_browser_info(web_driver, headless=browser_config.headless)
    request.node.browser_info = (
        f"{info.browser_name} {info.browser_version} ({info.platform_name}, "
        f"headless={info.headless})"
    )

    yield web_driver

    rep_setup = getattr(request.node, "rep_setup", None)
    rep_call = getattr(request.node, "rep_call", None)
    failed = bool((rep_setup and rep_setup.failed) or (rep_call and rep_call.failed))

    if failed:
        screenshot_path = capture_screenshot(web_driver, test_id=request.node.nodeid)
        if screenshot_path:
            request.node.screenshot_path = screenshot_path
            records = getattr(request.config, "_testpilot_records", {})
            if request.node.nodeid in records:
                records[request.node.nodeid]["screenshot_path"] = screenshot_path

    try:
        web_driver.quit()
    except Exception as exc:
        logger.warning("Error closing WebDriver: %s", exc)


@pytest.fixture(scope="function")
def logged_in_driver(
    driver: WebDriver,
    base_url: str,
    request: pytest.FixtureRequest,
    app_config,
) -> WebDriver:
    """Provide an authenticated WebDriver session already on the inventory page."""
    from pages.login_page import LoginPage

    username = (
        request.config.getoption("--test-user")
        or os.getenv("TESTPILOT_TEST_USER")
        or app_config.credentials.standard_user
    )
    login_page = LoginPage(driver).open(base_url)
    login_page.login(username, app_config.credentials.password)
    login_page.wait_for_url_contains("inventory.html")
    return driver


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Capture phase outcomes, tracebacks, and durations for TestPilot AI telemetry."""
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)

    records: Dict[str, Dict[str, Any]] = getattr(item.config, "_testpilot_records", {})
    nodeid = item.nodeid.replace("\\", "/")
    module = nodeid.split("::")[0]
    record = records.setdefault(
        nodeid,
        {
            "test_id": nodeid,
            "module": module,
            "test_name": item.name,
            "outcome": "passed",
            "phase": "call",
            "duration_sec": 0.0,
            "exception_type": "",
            "error_message": "",
            "traceback_text": "",
            "browser_info": getattr(item, "browser_info", "chrome (not launched)"),
            "screenshot_path": getattr(item, "screenshot_path", None),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )

    record["duration_sec"] = round(record["duration_sec"] + float(rep.duration), 4)
    if hasattr(item, "browser_info"):
        record["browser_info"] = getattr(item, "browser_info")
    if hasattr(item, "screenshot_path") and getattr(item, "screenshot_path"):
        record["screenshot_path"] = getattr(item, "screenshot_path")

    if rep.failed:
        record["outcome"] = "error" if rep.when in {"setup", "teardown"} else "failed"
        record["phase"] = rep.when
        if call.excinfo is not None:
            record["exception_type"] = call.excinfo.typename
            record["error_message"] = str(call.excinfo.value).splitlines()[0][:500]
        record["traceback_text"] = rep.longreprtext
    elif rep.skipped and record["outcome"] == "passed":
        record["outcome"] = "skipped"
        record["phase"] = rep.when


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Persist structured per-test telemetry JSON if TESTPILOT_RAW_RESULTS_PATH is set."""
    raw_path = os.getenv("TESTPILOT_RAW_RESULTS_PATH")
    if not raw_path:
        return

    records: Dict[str, Dict[str, Any]] = getattr(session.config, "_testpilot_records", {})
    ordered: List[Dict[str, Any]] = list(records.values())
    out_file = Path(raw_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(ordered, indent=2), encoding="utf-8")

"""CLI entry point for running TestPilot AI suites from terminal or CI/CD pipelines."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List

from automation.execution_manager import ExecutionManager
from automation.test_discovery import list_test_modules
from utils.config import get_config


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments for headless/CI test execution."""
    cfg = get_config()
    parser = argparse.ArgumentParser(
        description="TestPilot AI — Automated Selenium & Defect Intelligence CLI"
    )
    parser.add_argument(
        "--modules",
        nargs="+",
        default=["tests"],
        help="Pytest module paths or directories to execute (default: tests).",
    )
    parser.add_argument(
        "--base-url",
        default=cfg.base_url,
        help="Target application URL (validated against TESTPILOT_ALLOWED_DOMAINS).",
    )
    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run Chrome with visible browser window instead of headless mode.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=cfg.browser.explicit_timeout,
        help="Explicit WebDriverWait timeout in seconds.",
    )
    parser.add_argument(
        "--test-user",
        default=cfg.credentials.standard_user,
        help="Username for authenticated test fixtures (e.g., standard_user or problem_user).",
    )
    parser.add_argument(
        "--list-modules",
        action="store_true",
        help="List discoverable test modules and exit.",
    )
    return parser.parse_args(argv)


def main() -> int:
    """Execute TestPilot AI test suite and print summary JSON."""
    args = parse_args()
    if args.list_modules:
        for mod in list_test_modules():
            print(mod)
        return 0

    result = ExecutionManager().execute_suite(
        targets=args.modules,
        base_url=args.base_url,
        headless=not args.headed,
        timeout=args.timeout,
        test_user=args.test_user,
    )
    summary = result["run_summary"]
    print(json.dumps(summary, indent=2))
    return 0 if summary["failed"] == 0 and summary["errors"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

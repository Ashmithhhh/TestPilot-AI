"""High-level orchestration linking test execution, bug detection, AI analysis, and storage."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from ai_analysis.analyzer import AIAnalyzer
from analytics.report_generator import ReportGenerator
from analytics.storage import HistoryStorage
from automation.test_runner import PytestRunner
from bug_engine.bug_reporter import BugReporter
from bug_engine.detector import BugDetector
from bug_engine.models import BugRecord, FailureContext
from utils.config import get_config
from utils.logger import get_logger

logger = get_logger("execution_manager")


class ExecutionManager:
    """Coordinates end-to-end test execution, defect detection, reporting, and persistence."""

    def __init__(
        self,
        runner: Optional[PytestRunner] = None,
        detector: Optional[BugDetector] = None,
        bug_reporter: Optional[BugReporter] = None,
        report_generator: Optional[ReportGenerator] = None,
        storage: Optional[HistoryStorage] = None,
        ai_analyzer: Optional[AIAnalyzer] = None,
    ) -> None:
        self.runner = runner or PytestRunner()
        self.detector = detector or BugDetector()
        self.bug_reporter = bug_reporter or BugReporter()
        self.report_generator = report_generator or ReportGenerator()
        self.storage = storage or HistoryStorage()
        self.ai_analyzer = ai_analyzer or AIAnalyzer()

    @staticmethod
    def generate_run_id() -> str:
        """Create a sortable unique run identifier."""
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        suffix = uuid.uuid4().hex[:4].upper()
        return f"RUN_{stamp}_{suffix}"

    def execute_suite(
        self,
        targets: Optional[List[str]] = None,
        base_url: Optional[str] = None,
        headless: bool = True,
        timeout: int = 10,
        test_user: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Run tests, classify failures into bugs, run AI analysis, export reports, and save history."""
        cfg = get_config()
        run_id = self.generate_run_id()
        timestamp = datetime.now(timezone.utc).isoformat()
        resolved_url = base_url or cfg.base_url
        resolved_user = test_user or cfg.credentials.standard_user
        selected_targets = targets or ["tests"]

        raw = self.runner.run(
            run_id=run_id,
            targets=selected_targets,
            base_url=resolved_url,
            headless=headless,
            timeout=timeout,
            test_user=resolved_user,
        )

        records = raw.records
        total = len(records)
        passed = sum(1 for r in records if r.get("outcome") == "passed")
        failed = sum(1 for r in records if r.get("outcome") == "failed")
        errors = sum(1 for r in records if r.get("outcome") == "error")
        skipped = sum(1 for r in records if r.get("outcome") == "skipped")
        pass_rate = round((passed / total) * 100.0, 2) if total > 0 else 0.0

        failures = [
            FailureContext(
                run_id=run_id,
                test_id=r["test_id"],
                test_name=r["test_name"],
                module=r["module"],
                status=r["outcome"],
                phase=r.get("phase", "call"),
                exception_type=r.get("exception_type", ""),
                error_message=r.get("error_message", ""),
                traceback_text=r.get("traceback_text", ""),
                duration_sec=float(r.get("duration_sec", 0.0)),
                browser_info=r.get("browser_info", "chrome"),
                timestamp=r.get("timestamp", timestamp),
                screenshot_path=r.get("screenshot_path"),
                target_url=resolved_url,
            )
            for r in records
            if r.get("outcome") in {"failed", "error"}
        ]

        bugs: List[BugRecord] = self.detector.process_failures(failures)
        ai_results = [a.to_dict() for a in self.ai_analyzer.analyze_batch(bugs)]

        self.bug_reporter.save_json(bugs, run_id)
        self.bug_reporter.save_csv(bugs, run_id)

        run_summary: Dict[str, Any] = {
            "run_id": run_id,
            "timestamp": timestamp,
            "target_url": resolved_url,
            "test_user": resolved_user,
            "selected_modules": selected_targets,
            "browser": cfg.browser.browser,
            "headless": headless,
            "total_tests": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "pass_rate": pass_rate,
            "duration_sec": raw.duration_sec,
            "total_bugs": len(bugs),
            "confirmed_bugs": sum(1 for b in bugs if b.is_confirmed_app_defect),
            "html_report_path": raw.html_report_path,
            "status": "COMPLETED" if raw.exit_code in {0, 1} else "ERROR",
        }

        bug_dicts = [b.to_dict() for b in bugs]
        json_path = self.report_generator.generate_json_report(
            run_summary=run_summary,
            test_results=records,
            bugs=bug_dicts,
            ai_analyses=ai_results,
        )
        csv_path = self.report_generator.generate_csv_report(run_id, records)
        run_summary["json_report_path"] = json_path.as_posix()
        run_summary["csv_report_path"] = csv_path.as_posix()

        self.storage.save_run(
            run_summary=run_summary,
            test_results=records,
            bugs=bugs,
            ai_analyses=ai_results,
        )

        return {
            "run_summary": run_summary,
            "test_results": records,
            "bugs": bug_dicts,
            "ai_analyses": ai_results,
            "stdout": raw.stdout,
            "stderr": raw.stderr,
        }

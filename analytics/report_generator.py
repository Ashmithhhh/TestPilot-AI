"""JSON and CSV execution report generation for TestPilot AI."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from utils.config import get_config
from utils.logger import get_logger

logger = get_logger("report_generator")


class ReportGenerator:
    """Exports consolidated JSON and CSV reports for test runs."""

    def __init__(self, reports_dir: Optional[Path] = None) -> None:
        self.reports_dir = reports_dir or get_config().reports_dir
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate_json_report(
        self,
        run_summary: Dict[str, Any],
        test_results: List[Dict[str, Any]],
        bugs: List[Dict[str, Any]],
        ai_analyses: Optional[List[Dict[str, Any]]] = None,
    ) -> Path:
        """Write full execution telemetry, defects, and AI notes to JSON."""
        run_id = run_summary["run_id"]
        out_path = self.reports_dir / f"execution_{run_id}.json"
        latest_path = self.reports_dir / "latest_execution.json"

        payload = {
            "run_summary": run_summary,
            "test_results": test_results,
            "bugs": bugs,
            "ai_analyses": ai_analyses or [],
        }
        serialized = json.dumps(payload, indent=2)
        out_path.write_text(serialized, encoding="utf-8")
        latest_path.write_text(serialized, encoding="utf-8")
        logger.info("Generated JSON execution report: %s", out_path.as_posix())
        return out_path

    def generate_csv_report(
        self,
        run_id: str,
        test_results: List[Dict[str, Any]],
    ) -> Path:
        """Export per-test execution results to a CSV file."""
        out_path = self.reports_dir / f"execution_{run_id}.csv"
        columns = [
            "test_id",
            "module",
            "test_name",
            "outcome",
            "duration_sec",
            "exception_type",
            "error_message",
            "screenshot_path",
            "timestamp",
        ]
        df = pd.DataFrame(test_results, columns=columns)
        df.to_csv(out_path, index=False, encoding="utf-8")
        logger.info("Generated CSV execution report: %s", out_path.as_posix())
        return out_path

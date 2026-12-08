"""Bug report serialization to JSON and CSV artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

import pandas as pd

from bug_engine.models import BugRecord
from utils.config import get_config
from utils.logger import get_logger

logger = get_logger("bug_reporter")


class BugReporter:
    """Persists detected BugRecord collections to JSON and CSV formats."""

    def __init__(self, reports_dir: Optional[Path] = None) -> None:
        self.reports_dir = reports_dir or get_config().reports_dir
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def save_json(self, bugs: List[BugRecord], run_id: str) -> Path:
        """Write run-specific and latest bug report JSON files."""
        payload = {
            "run_id": run_id,
            "total_bugs": len(bugs),
            "confirmed_app_defects": sum(1 for b in bugs if b.is_confirmed_app_defect),
            "bugs": [b.to_dict() for b in bugs],
        }
        run_path = self.reports_dir / f"bugs_{run_id}.json"
        latest_path = self.reports_dir / "latest_bugs.json"

        content = json.dumps(payload, indent=2)
        run_path.write_text(content, encoding="utf-8")
        latest_path.write_text(content, encoding="utf-8")
        logger.info("Saved %d bug record(s) to %s", len(bugs), run_path.as_posix())
        return run_path

    def save_csv(self, bugs: List[BugRecord], run_id: str) -> Path:
        """Write run-specific bug report CSV file."""
        csv_path = self.reports_dir / f"bugs_{run_id}.csv"
        rows = [b.to_dict() for b in bugs]
        columns = [
            "bug_id",
            "run_id",
            "test_case_id",
            "title",
            "category",
            "severity",
            "priority",
            "triage_status",
            "is_confirmed_app_defect",
            "exception_type",
            "error_message",
            "browser_info",
            "timestamp",
            "screenshot_path",
            "execution_status",
            "description",
            "classification_reason",
        ]
        df = pd.DataFrame(rows, columns=columns)
        df.to_csv(csv_path, index=False, encoding="utf-8")
        logger.info("Exported bug CSV to %s", csv_path.as_posix())
        return csv_path

    def load_latest_bugs(self) -> List[dict]:
        """Load the most recent bug report JSON if present."""
        latest_path = self.reports_dir / "latest_bugs.json"
        if not latest_path.exists():
            return []
        try:
            data = json.loads(latest_path.read_text(encoding="utf-8"))
            return data.get("bugs", [])
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed reading latest bug report: %s", exc)
            return []

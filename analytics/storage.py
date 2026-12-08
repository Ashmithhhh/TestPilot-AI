"""SQLite persistence layer for test runs, test case outcomes, defects, and AI analyses."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from bug_engine.models import BugRecord
from utils.config import get_config
from utils.logger import get_logger

logger = get_logger("storage")


class HistoryStorage:
    """Manages persistent SQLite storage for regression comparisons and analytics."""

    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db_path = db_path or get_config().db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        """Create required SQLite tables if they do not yet exist."""
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS test_runs (
                    run_id TEXT PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    target_url TEXT NOT NULL,
                    test_user TEXT NOT NULL,
                    selected_modules TEXT NOT NULL,
                    browser TEXT NOT NULL,
                    headless INTEGER NOT NULL,
                    total_tests INTEGER NOT NULL,
                    passed INTEGER NOT NULL,
                    failed INTEGER NOT NULL,
                    skipped INTEGER NOT NULL,
                    errors INTEGER NOT NULL,
                    pass_rate REAL NOT NULL,
                    duration_sec REAL NOT NULL,
                    total_bugs INTEGER NOT NULL,
                    confirmed_bugs INTEGER NOT NULL,
                    html_report_path TEXT,
                    json_report_path TEXT,
                    csv_report_path TEXT,
                    status TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS test_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    test_id TEXT NOT NULL,
                    module TEXT NOT NULL,
                    test_name TEXT NOT NULL,
                    outcome TEXT NOT NULL,
                    duration_sec REAL NOT NULL,
                    exception_type TEXT,
                    error_message TEXT,
                    screenshot_path TEXT,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES test_runs(run_id)
                );

                CREATE TABLE IF NOT EXISTS bugs (
                    bug_id TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL,
                    test_case_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    triage_status TEXT NOT NULL,
                    is_confirmed_app_defect INTEGER NOT NULL,
                    classification_reason TEXT NOT NULL,
                    exception_type TEXT,
                    error_message TEXT,
                    browser_info TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    screenshot_path TEXT,
                    execution_status TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES test_runs(run_id)
                );

                CREATE TABLE IF NOT EXISTS ai_analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    bug_id TEXT NOT NULL,
                    test_case_id TEXT NOT NULL,
                    failure_cluster TEXT NOT NULL,
                    likely_root_cause TEXT NOT NULL,
                    debugging_steps TEXT NOT NULL,
                    disclaimer TEXT NOT NULL,
                    provider TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (run_id) REFERENCES test_runs(run_id)
                );

                CREATE INDEX IF NOT EXISTS idx_test_results_run ON test_results(run_id);
                CREATE INDEX IF NOT EXISTS idx_bugs_run ON bugs(run_id);
                CREATE INDEX IF NOT EXISTS idx_ai_run ON ai_analyses(run_id);
                """
            )

    def save_run(
        self,
        run_summary: Dict[str, Any],
        test_results: List[Dict[str, Any]],
        bugs: List[BugRecord],
        ai_analyses: Optional[List[Dict[str, Any]]] = None,
    ) -> None:
        """Persist a full execution run, its per-test outcomes, bugs, and AI insights."""
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO test_runs (
                    run_id, timestamp, target_url, test_user, selected_modules,
                    browser, headless, total_tests, passed, failed, skipped, errors,
                    pass_rate, duration_sec, total_bugs, confirmed_bugs,
                    html_report_path, json_report_path, csv_report_path, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_summary["run_id"],
                    run_summary["timestamp"],
                    run_summary["target_url"],
                    run_summary.get("test_user", "standard_user"),
                    json.dumps(run_summary.get("selected_modules", [])),
                    run_summary.get("browser", "chrome"),
                    1 if run_summary.get("headless", True) else 0,
                    run_summary["total_tests"],
                    run_summary["passed"],
                    run_summary["failed"],
                    run_summary["skipped"],
                    run_summary.get("errors", 0),
                    run_summary["pass_rate"],
                    run_summary["duration_sec"],
                    len(bugs),
                    sum(1 for b in bugs if b.is_confirmed_app_defect),
                    run_summary.get("html_report_path"),
                    run_summary.get("json_report_path"),
                    run_summary.get("csv_report_path"),
                    run_summary.get("status", "COMPLETED"),
                ),
            )

            conn.execute(
                "DELETE FROM test_results WHERE run_id = ?",
                (run_summary["run_id"],),
            )
            for item in test_results:
                conn.execute(
                    """
                    INSERT INTO test_results (
                        run_id, test_id, module, test_name, outcome,
                        duration_sec, exception_type, error_message,
                        screenshot_path, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_summary["run_id"],
                        item["test_id"],
                        item["module"],
                        item["test_name"],
                        item["outcome"],
                        item["duration_sec"],
                        item.get("exception_type", ""),
                        item.get("error_message", ""),
                        item.get("screenshot_path"),
                        item.get("timestamp", run_summary["timestamp"]),
                    ),
                )

            conn.execute(
                "DELETE FROM bugs WHERE run_id = ?",
                (run_summary["run_id"],),
            )
            for bug in bugs:
                conn.execute(
                    """
                    INSERT INTO bugs (
                        bug_id, run_id, test_case_id, title, description,
                        category, severity, priority, triage_status,
                        is_confirmed_app_defect, classification_reason,
                        exception_type, error_message, browser_info,
                        timestamp, screenshot_path, execution_status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        bug.bug_id,
                        bug.run_id,
                        bug.test_case_id,
                        bug.title,
                        bug.description,
                        bug.category,
                        bug.severity,
                        bug.priority,
                        bug.triage_status,
                        1 if bug.is_confirmed_app_defect else 0,
                        bug.classification_reason,
                        bug.exception_type,
                        bug.error_message,
                        bug.browser_info,
                        bug.timestamp,
                        bug.screenshot_path,
                        bug.execution_status,
                    ),
                )

            if ai_analyses is not None:
                conn.execute(
                    "DELETE FROM ai_analyses WHERE run_id = ?",
                    (run_summary["run_id"],),
                )
                for analysis in ai_analyses:
                    conn.execute(
                        """
                        INSERT INTO ai_analyses (
                            run_id, bug_id, test_case_id, failure_cluster,
                            likely_root_cause, debugging_steps, disclaimer,
                            provider, timestamp
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            run_summary["run_id"],
                            analysis["bug_id"],
                            analysis["test_case_id"],
                            analysis["failure_cluster"],
                            analysis["likely_root_cause"],
                            json.dumps(analysis.get("debugging_steps", [])),
                            analysis["disclaimer"],
                            analysis["provider"],
                            analysis.get("timestamp", run_summary["timestamp"]),
                        ),
                    )
        logger.info("Persisted run %s to SQLite history.", run_summary["run_id"])

    def get_recent_runs(self, limit: int = 25) -> List[Dict[str, Any]]:
        """Return recent test runs ordered newest first."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM test_runs ORDER BY timestamp DESC LIMIT ?",
                (limit,),
            ).fetchall()
        results: List[Dict[str, Any]] = []
        for row in rows:
            item = dict(row)
            item["selected_modules"] = json.loads(item.get("selected_modules") or "[]")
            item["headless"] = bool(item.get("headless", 1))
            results.append(item)
        return results

    def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """Fetch a single test run summary by ID."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM test_runs WHERE run_id = ?",
                (run_id,),
            ).fetchone()
        if not row:
            return None
        item = dict(row)
        item["selected_modules"] = json.loads(item.get("selected_modules") or "[]")
        item["headless"] = bool(item.get("headless", 1))
        return item

    def get_run_test_results(self, run_id: str) -> List[Dict[str, Any]]:
        """Return all per-test execution records for a given run."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM test_results WHERE run_id = ? ORDER BY id ASC",
                (run_id,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_run_bugs(self, run_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Return bugs for a specific run, or all recent bugs if run_id is None."""
        with self._connect() as conn:
            if run_id:
                rows = conn.execute(
                    "SELECT * FROM bugs WHERE run_id = ? ORDER BY timestamp DESC",
                    (run_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM bugs ORDER BY timestamp DESC LIMIT 200"
                ).fetchall()
        items: List[Dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            d["is_confirmed_app_defect"] = bool(d.get("is_confirmed_app_defect", 0))
            items.append(d)
        return items

    def get_run_ai_analyses(self, run_id: str) -> List[Dict[str, Any]]:
        """Return AI failure analysis records for a run."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM ai_analyses WHERE run_id = ? ORDER BY id ASC",
                (run_id,),
            ).fetchall()
        results: List[Dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            d["debugging_steps"] = json.loads(d.get("debugging_steps") or "[]")
            results.append(d)
        return results

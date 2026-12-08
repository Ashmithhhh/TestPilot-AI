"""Pytest subprocess runner producing HTML reports and structured raw telemetry."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from utils.config import get_config
from utils.logger import get_logger
from utils.url_validator import validate_target_url

logger = get_logger("test_runner")


@dataclass(frozen=True)
class RawExecutionOutput:
    """Low-level output returned by PytestRunner."""

    run_id: str
    exit_code: int
    duration_sec: float
    html_report_path: str
    raw_results_path: str
    records: List[Dict[str, Any]]
    stdout: str
    stderr: str


class PytestRunner:
    """Executes selected pytest modules or full suite with configurable runtime flags."""

    def run(
        self,
        run_id: str,
        targets: Optional[List[str]] = None,
        base_url: Optional[str] = None,
        headless: bool = True,
        timeout: int = 10,
        test_user: Optional[str] = None,
    ) -> RawExecutionOutput:
        """Run pytest in a clean subprocess and capture structured test telemetry."""
        cfg = get_config()
        resolved_url = validate_target_url(
            base_url or cfg.base_url,
            cfg.allowed_domains,
        )
        selected_targets = targets or ["tests"]

        html_report = cfg.reports_dir / f"report_{run_id}.html"
        raw_json = cfg.reports_dir / f"raw_{run_id}.json"

        cmd: List[str] = [
            sys.executable,
            "-m",
            "pytest",
            *selected_targets,
            f"--base-url={resolved_url}",
            f"--headless={'true' if headless else 'false'}",
            f"--timeout={int(timeout)}",
            f"--html={html_report.as_posix()}",
            "--self-contained-html",
        ]
        if test_user:
            cmd.append(f"--test-user={test_user}")

        env = os.environ.copy()
        env["TESTPILOT_RAW_RESULTS_PATH"] = str(raw_json)
        env["TESTPILOT_BASE_URL"] = resolved_url
        env["TESTPILOT_HEADLESS"] = "true" if headless else "false"
        env["TESTPILOT_TIMEOUT"] = str(int(timeout))

        logger.info("Starting pytest execution %s: %s", run_id, " ".join(cmd))
        start = time.perf_counter()
        proc = subprocess.run(
            cmd,
            cwd=str(cfg.base_dir),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        duration = round(time.perf_counter() - start, 3)

        records: List[Dict[str, Any]] = []
        if raw_json.exists():
            try:
                records = json.loads(raw_json.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                logger.error("Failed parsing raw telemetry JSON %s: %s", raw_json, exc)

        logger.info(
            "Finished pytest execution %s (exit=%d, duration=%.2fs, tests=%d)",
            run_id,
            proc.returncode,
            duration,
            len(records),
        )
        return RawExecutionOutput(
            run_id=run_id,
            exit_code=proc.returncode,
            duration_sec=duration,
            html_report_path=html_report.as_posix() if html_report.exists() else "",
            raw_results_path=raw_json.as_posix() if raw_json.exists() else "",
            records=records,
            stdout=proc.stdout,
            stderr=proc.stderr,
        )

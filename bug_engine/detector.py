"""Bug Detection Engine converting test failures into structured defect records."""

from __future__ import annotations

import uuid
from typing import Iterable, List

from bug_engine.classifier import DefectClassifier
from bug_engine.models import BugRecord, FailureContext
from bug_engine.severity import SeverityScorer
from utils.logger import get_logger

logger = get_logger("bug_detector")


class BugDetector:
    """Processes failure contexts to detect, classify, and prioritize defects."""

    def __init__(
        self,
        classifier: DefectClassifier | None = None,
        scorer: SeverityScorer | None = None,
    ) -> None:
        self.classifier = classifier or DefectClassifier()
        self.scorer = scorer or SeverityScorer()

    @staticmethod
    def generate_bug_id(sequence: int) -> str:
        """Generate a unique, readable Bug ID."""
        short_hex = uuid.uuid4().hex[:6].upper()
        return f"BUG-{sequence:03d}-{short_hex}"

    @staticmethod
    def _build_title(ctx: FailureContext, category: str) -> str:
        """Build a concise human-readable bug title."""
        readable_test = ctx.test_name.replace("test_", "").replace("_", " ").strip().title()
        return f"[{category}] {readable_test}"

    @staticmethod
    def _build_description(ctx: FailureContext, reason: str) -> str:
        """Build a detailed defect description with exception and reproduction context."""
        return (
            f"Test '{ctx.test_id}' failed during '{ctx.phase}' phase with "
            f"{ctx.exception_type or 'Error'}: {ctx.error_message}. "
            f"Classification notes: {reason}"
        )

    def process_failure(self, ctx: FailureContext, sequence: int = 1) -> BugRecord:
        """Classify and score a single test failure into a BugRecord."""
        classification = self.classifier.classify(ctx)
        scoring = self.scorer.assign(
            ctx=ctx,
            category=classification.category,
            is_confirmed_app_defect=classification.is_confirmed_app_defect,
        )

        bug_id = self.generate_bug_id(sequence)
        record = BugRecord(
            bug_id=bug_id,
            run_id=ctx.run_id,
            test_case_id=ctx.test_id,
            title=self._build_title(ctx, classification.category),
            description=self._build_description(ctx, classification.reason),
            category=classification.category,
            severity=scoring.severity,
            priority=scoring.priority,
            triage_status=classification.triage_status,
            is_confirmed_app_defect=classification.is_confirmed_app_defect,
            classification_reason=classification.reason,
            exception_type=ctx.exception_type,
            error_message=ctx.error_message,
            browser_info=ctx.browser_info,
            timestamp=ctx.timestamp,
            screenshot_path=ctx.screenshot_path,
            execution_status=ctx.status.upper(),
        )
        logger.info(
            "Detected %s | %s | %s (%s/%s) | triage=%s",
            record.bug_id,
            record.test_case_id,
            record.category,
            record.severity,
            record.priority,
            record.triage_status,
        )
        return record

    def process_failures(self, failures: Iterable[FailureContext]) -> List[BugRecord]:
        """Process a batch of FailureContext objects into BugRecord entries."""
        return [
            self.process_failure(ctx, sequence=idx)
            for idx, ctx in enumerate(failures, start=1)
        ]

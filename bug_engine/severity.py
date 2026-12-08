"""Severity and priority scoring logic for classified defects."""

from __future__ import annotations

from dataclasses import dataclass

from bug_engine.models import FailureContext


@dataclass(frozen=True)
class SeverityAssignment:
    """Calculated severity and priority pair."""

    severity: str
    priority: str


class SeverityScorer:
    """Determines defect Severity (Critical..Low) and Priority (P0..P3)."""

    def assign(
        self,
        ctx: FailureContext,
        category: str,
        is_confirmed_app_defect: bool,
    ) -> SeverityAssignment:
        """Compute severity and priority using module criticality and failure type."""
        module_lower = ctx.module.lower()
        test_lower = ctx.test_name.lower()

        if not is_confirmed_app_defect:
            if category == "Automation/Infrastructure Error":
                return SeverityAssignment(severity="Low", priority="P3")
            return SeverityAssignment(severity="Medium", priority="P2")

        # Critical checkout / authentication blockers
        if "checkout" in module_lower and (
            "completion" in test_lower or "totals" in test_lower
        ):
            return SeverityAssignment(severity="Critical", priority="P0")

        if "login" in module_lower and "valid" in test_lower:
            return SeverityAssignment(severity="Critical", priority="P0")

        # High-impact functional, validation, or navigation failures
        if category in {"Functional Bug", "Navigation Bug"}:
            if any(k in module_lower for k in ("checkout", "cart", "login")):
                return SeverityAssignment(severity="High", priority="P1")
            return SeverityAssignment(severity="Medium", priority="P2")

        if category == "Validation Bug":
            if any(k in module_lower for k in ("login", "checkout")):
                return SeverityAssignment(severity="High", priority="P1")
            return SeverityAssignment(severity="Medium", priority="P2")

        if category == "UI Bug":
            if "image" in test_lower or "missing" in test_lower or "required" in test_lower:
                return SeverityAssignment(severity="Medium", priority="P2")
            return SeverityAssignment(severity="Low", priority="P3")

        return SeverityAssignment(severity="Medium", priority="P2")

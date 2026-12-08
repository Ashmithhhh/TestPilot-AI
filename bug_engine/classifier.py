"""Rule-based failure classifier distinguishing app bugs from infra/flaky errors."""

from __future__ import annotations

from dataclasses import dataclass

from bug_engine.models import FailureContext


@dataclass(frozen=True)
class ClassificationResult:
    """Outcome of classifying a test failure."""

    category: str
    triage_status: str
    is_confirmed_app_defect: bool
    reason: str


class DefectClassifier:
    """Classifies Selenium/Pytest failures into defect categories and triage states."""

    _INFRA_EXCEPTIONS = {
        "WebDriverException",
        "NoSuchDriverException",
        "SessionNotCreatedException",
        "InvalidSessionIdException",
        "ConnectionError",
        "UnauthorizedTargetError",
        "OSError",
    }

    _FLAKY_SELENIUM_EXCEPTIONS = {
        "StaleElementReferenceException",
        "ElementClickInterceptedException",
        "ElementNotInteractableException",
    }

    _TIMEOUT_EXCEPTIONS = {
        "TimeoutException",
        "ReadTimeoutError",
        "TimeoutError",
    }

    def classify(self, ctx: FailureContext) -> ClassificationResult:
        """Classify a test failure without blindly marking infra issues as app bugs."""
        exc = (ctx.exception_type or "").strip()
        msg_lower = f"{ctx.error_message}\n{ctx.traceback_text}".lower()
        test_lower = f"{ctx.module} {ctx.test_name}".lower()

        # 1. Setup/teardown failures or WebDriver/network errors -> Automation/Infra
        if ctx.phase in {"setup", "teardown"} or exc in self._INFRA_EXCEPTIONS:
            return ClassificationResult(
                category="Automation/Infrastructure Error",
                triage_status="Automation/Environment Error",
                is_confirmed_app_defect=False,
                reason=(
                    f"Failure occurred during '{ctx.phase}' phase or raised '{exc}', "
                    "indicating driver, environment, or network instability rather than "
                    "a verified application defect."
                ),
            )

        # 2. Timeouts -> Timeout Error (triage needed: slow network vs missing page state)
        if exc in self._TIMEOUT_EXCEPTIONS or "timeoutexception" in msg_lower:
            return ClassificationResult(
                category="Timeout Error",
                triage_status="Needs Triage (Timeout/Flaky)",
                is_confirmed_app_defect=False,
                reason=(
                    "Explicit wait timed out waiting for an expected DOM or URL state. "
                    "Requires triage to distinguish slow network latency from a broken flow."
                ),
            )

        # 3. Selenium interaction exceptions -> Automation/Flaky candidate
        if exc in self._FLAKY_SELENIUM_EXCEPTIONS or exc == "NoSuchElementException":
            return ClassificationResult(
                category="Automation/Infrastructure Error",
                triage_status="Needs Triage (Timeout/Flaky)",
                is_confirmed_app_defect=False,
                reason=(
                    f"Selenium raised '{exc}' during element interaction; could reflect "
                    "selector drift, DOM re-render timing, or a missing UI control."
                ),
            )

        # 4. Assertion failures -> analyze domain context
        if exc == "AssertionError" or "assertionerror" in msg_lower:
            name_and_msg = f"{ctx.test_name} {ctx.error_message}".lower()

            if any(
                kw in msg_lower or kw in test_lower
                for kw in (
                    "image",
                    "naturalwidth",
                    "visible",
                    "title",
                    "layout",
                    "footer",
                    "header",
                    "sidebar",
                    "duplicate",
                )
            ) or "test_ui_validation" in ctx.module.lower() and "navigation" not in name_and_msg and "logout" not in name_and_msg:
                return ClassificationResult(
                    category="UI Bug",
                    triage_status="Confirmed App Defect",
                    is_confirmed_app_defect=True,
                    reason="Assertion failed on UI element visibility, title, layout, or media resource.",
                )

            if any(
                kw in msg_lower or kw in test_lower
                for kw in ("url", "redirect", "navigate", "navigation", "back_home", "logout")
            ):
                return ClassificationResult(
                    category="Navigation Bug",
                    triage_status="Confirmed App Defect",
                    is_confirmed_app_defect=True,
                    reason="Assertion failed on route/URL navigation or page transition.",
                )

            if any(
                kw in name_and_msg
                for kw in (
                    "error",
                    "required",
                    "validation",
                    "invalid",
                    "empty",
                    "locked",
                    "whitespace",
                )
            ):
                return ClassificationResult(
                    category="Validation Bug",
                    triage_status="Confirmed App Defect",
                    is_confirmed_app_defect=True,
                    reason="Assertion failed on input validation or error message behavior.",
                )

            return ClassificationResult(
                category="Functional Bug",
                triage_status="Confirmed App Defect",
                is_confirmed_app_defect=True,
                reason="Business logic or functional workflow assertion did not match expected output.",
            )

        # 5. Fallback for unexpected Python exceptions inside test code
        return ClassificationResult(
            category="Automation/Infrastructure Error",
            triage_status="Automation/Environment Error",
            is_confirmed_app_defect=False,
            reason=f"Unhandled '{exc or 'Exception'}' raised in test execution; review stack trace.",
        )

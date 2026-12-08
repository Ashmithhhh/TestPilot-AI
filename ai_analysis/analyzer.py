"""AI-assisted failure analysis engine with deterministic clustering and optional LLM."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional

from ai_analysis.llm_provider import OptionalLLMClient
from bug_engine.models import BugRecord
from utils.logger import get_logger

logger = get_logger("ai_analyzer")

ADVISORY_DISCLAIMER = (
    "Advisory analysis only: suggests possible root causes from failure patterns "
    "and does not confirm an application defect without human or deterministic verification."
)


@dataclass(frozen=True)
class AIAnalysisResult:
    """Structured failure analysis output for a single bug/failure record."""

    run_id: str
    bug_id: str
    test_case_id: str
    failure_cluster: str
    likely_root_cause: str
    debugging_steps: List[str]
    disclaimer: str
    provider: str
    timestamp: str

    def to_dict(self) -> Dict[str, Any]:
        """Serialize analysis result into a dictionary."""
        return asdict(self)


class AIAnalyzer:
    """Analyzes failures, suggests possible root causes, and groups similar errors."""

    def __init__(self, llm_client: Optional[OptionalLLMClient] = None) -> None:
        self.llm_client = llm_client or OptionalLLMClient()

    @staticmethod
    def _infer_cluster(bug: BugRecord) -> str:
        """Assign a normalized failure cluster label for grouping similar failures."""
        text = f"{bug.title} {bug.error_message} {bug.test_case_id} {bug.exception_type}".lower()

        if "image" in text or "naturalwidth" in text or "duplicate product image" in text:
            return "UI Media & Image Resource Defect"
        if "timeoutexception" in text or bug.category == "Timeout Error":
            return "Explicit Wait / Async Timing Timeout"
        if "nosuchelement" in text or "staleelement" in text or "intercepted" in text:
            return "DOM Locator / Element Timing Drift"
        if "webdriver" in text or "nosuchdriver" in text or "connection" in text:
            return "Browser / Environment Infrastructure"
        if bug.category == "Validation Bug":
            return "Form Input & Error Validation"
        if bug.category == "Navigation Bug":
            return "Routing & Navigation Transition"
        if "checkout" in text or "subtotal" in text or "total" in text or "cart" in text:
            return "Cart / Checkout Business Logic"
        if "login" in text or "locked" in text:
            return "Authentication & Session Flow"
        return "General Functional Assertion"

    @staticmethod
    def _rule_based_diagnosis(bug: BugRecord, cluster: str) -> tuple[str, List[str]]:
        """Generate cautious possible root cause and targeted debugging checklist."""
        if cluster == "UI Media & Image Resource Defect":
            return (
                "Possible cause: Product image assets may have broken URLs, failed CDN loads, "
                "or duplicate placeholder images mapped across catalog items (e.g., SauceDemo problem_user).",
                [
                    "Inspect the captured failure screenshot to check which product cards show wrong or broken images.",
                    "Verify the <img> 'src' attributes and network 404 responses in browser DevTools.",
                    "Confirm whether the test ran against standard_user or an intentionally degraded test persona (problem_user).",
                ],
            )
        if cluster == "Explicit Wait / Async Timing Timeout":
            return (
                "Possible cause: Expected element or URL transition did not complete within the configured explicit timeout; "
                "this may be caused by slow network latency, a blocked request, or a missing state transition.",
                [
                    "Review the failure screenshot to determine which page or modal the browser was stuck on.",
                    "Check logs/testpilot.log for navigation timing and retry with an increased --timeout value.",
                    "Verify that prior workflow preconditions (e.g., login redirect or form submit) actually succeeded.",
                ],
            )
        if cluster == "DOM Locator / Element Timing Drift":
            return (
                "Possible cause: A CSS/ID/XPath locator could not be interacted with because the DOM structure changed, "
                "an overlay intercepted the click, or an element re-rendered mid-action.",
                [
                    "Inspect the failing Page Object locator against the current live DOM in Chrome DevTools.",
                    "Check the failure screenshot for overlapping banners, drawers, or unexpected modals.",
                    "Ensure explicit visibility/clickability waits wrap the element interaction.",
                ],
            )
        if cluster == "Browser / Environment Infrastructure":
            return (
                "Possible cause: ChromeDriver initialization, network DNS resolution, or browser session stability failed "
                "before or during test execution.",
                [
                    "Verify Chrome is installed and network access to the target URL is reachable.",
                    "Check logs/testpilot.log for WebDriver or Selenium Manager exit codes.",
                    "Re-run the smoke engine test (tests/test_smoke_engine.py) to isolate environment issues.",
                ],
            )
        if cluster == "Form Input & Error Validation":
            return (
                "Possible cause: Client-side or server-side validation message text or visibility differed from expected specification.",
                [
                    "Compare the actual error banner text in the traceback with the application's validation spec.",
                    "Inspect the failure screenshot to verify whether the validation banner rendered at all.",
                    "Confirm test input values (empty, whitespace, invalid) reached the input elements cleanly.",
                ],
            )
        if cluster == "Routing & Navigation Transition":
            return (
                "Possible cause: Clicking a navigation trigger did not route to the expected URL or redirected to an unexpected screen.",
                [
                    "Check the URL and page state visible in the failure screenshot.",
                    "Verify button/link click handlers and sidebar drawer animation timing.",
                    "Confirm session authentication cookies were still active before navigation.",
                ],
            )
        if cluster == "Cart / Checkout Business Logic":
            return (
                "Possible cause: Cart item state, badge count, price calculation, or checkout step progression diverged from expected values.",
                [
                    "Inspect the failure screenshot to compare displayed line items, prices, and totals against assertions.",
                    "Check whether previous cart items persisted unexpectedly across session state.",
                    "Verify rounding and tax calculation logic in Checkout Overview.",
                ],
            )

        return (
            "Possible cause: Application state or UI output did not match the test assertion; "
            "review assertion diff and screenshot evidence to confirm whether the defect is in the app or test.",
            [
                "Compare actual vs. expected values in the pytest assertion message.",
                "Inspect the associated failure screenshot and execution log timestamp.",
                "Re-run the single test module in isolation to rule out state leakage.",
            ],
        )

    def analyze_bug(self, bug: BugRecord) -> AIAnalysisResult:
        """Produce failure analysis for a BugRecord using rules and optional LLM."""
        cluster = self._infer_cluster(bug)
        cause, steps = self._rule_based_diagnosis(bug, cluster)
        provider = "rule-based"

        if self.llm_client.is_enabled():
            llm_out = self.llm_client.summarize_failure(
                {
                    "test_case_id": bug.test_case_id,
                    "category": bug.category,
                    "exception_type": bug.exception_type,
                    "error_message": bug.error_message,
                    "cluster": cluster,
                }
            )
            if llm_out:
                cause = llm_out["likely_root_cause"]
                if not cause.lower().startswith("possible cause"):
                    cause = f"Possible cause: {cause}"
                steps = [str(s) for s in llm_out["debugging_steps"]][:5]
                provider = f"llm:{self.llm_client.config.provider}"

        return AIAnalysisResult(
            run_id=bug.run_id,
            bug_id=bug.bug_id,
            test_case_id=bug.test_case_id,
            failure_cluster=cluster,
            likely_root_cause=cause,
            debugging_steps=steps,
            disclaimer=ADVISORY_DISCLAIMER,
            provider=provider,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    def analyze_batch(self, bugs: Iterable[BugRecord]) -> List[AIAnalysisResult]:
        """Analyze a collection of BugRecord objects."""
        return [self.analyze_bug(b) for b in bugs]

    @staticmethod
    def group_similar_failures(
        analyses: Iterable[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Group analyzed failures by cluster to highlight systemic patterns."""
        clusters: Dict[str, Dict[str, Any]] = {}
        for item in analyses:
            cluster_name = item.get("failure_cluster", "Uncategorized")
            entry = clusters.setdefault(
                cluster_name,
                {
                    "failure_cluster": cluster_name,
                    "count": 0,
                    "bug_ids": [],
                    "test_cases": [],
                    "sample_root_cause": item.get("likely_root_cause", ""),
                },
            )
            entry["count"] += 1
            entry["bug_ids"].append(item.get("bug_id"))
            entry["test_cases"].append(item.get("test_case_id"))

        return sorted(clusters.values(), key=lambda c: c["count"], reverse=True)

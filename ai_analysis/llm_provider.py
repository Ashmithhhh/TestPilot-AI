"""Optional external LLM integration for failure root-cause summarization."""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

import requests

from utils.config import LLMConfig, get_config
from utils.logger import get_logger

logger = get_logger("llm_provider")


class OptionalLLMClient:
    """Optional OpenAI-compatible chat completion client (disabled by default)."""

    def __init__(self, config: Optional[LLMConfig] = None) -> None:
        self.config = config or get_config().llm

    def is_enabled(self) -> bool:
        """Return True only when an external LLM provider and endpoint/key are configured."""
        if self.config.provider in {"", "none", "disabled", "rule-based"}:
            return False
        if self.config.provider == "ollama":
            return bool(self.config.model)
        return bool(self.config.api_key and self.config.model)

    def summarize_failure(self, failure_payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Request an optional failure hypothesis from an OpenAI-compatible endpoint.

        Returns None on disabled config or any network/parsing failure so callers
        always fall back cleanly to the deterministic rule-based analyzer.
        """
        if not self.is_enabled():
            return None

        base_url = self.config.base_url or (
            "http://localhost:11434/v1"
            if self.config.provider == "ollama"
            else "https://api.openai.com/v1"
        )
        endpoint = f"{base_url.rstrip('/')}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        prompt = (
            "You are assisting a QA automation engineer. Analyze this Selenium test failure "
            "and respond ONLY in JSON with keys: 'likely_root_cause' (string starting with "
            "'Possible cause: ') and 'debugging_steps' (array of 3 concise strings). "
            "Do not claim the bug is confirmed; only suggest possible causes.\n\n"
            f"Failure details:\n{json.dumps(failure_payload, indent=2)}"
        )

        body = {
            "model": self.config.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
        }

        try:
            response = requests.post(endpoint, headers=headers, json=body, timeout=15)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"].strip()
            parsed = json.loads(content)
            if (
                isinstance(parsed, dict)
                and isinstance(parsed.get("likely_root_cause"), str)
                and isinstance(parsed.get("debugging_steps"), list)
            ):
                return parsed
        except Exception as exc:
            logger.warning(
                "Optional LLM enrichment skipped (%s); falling back to rule-based engine.",
                exc,
            )
        return None

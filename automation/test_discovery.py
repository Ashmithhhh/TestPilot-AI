"""Dynamic pytest test discovery for TestPilot AI modules and test cases."""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List

from utils.config import get_config
from utils.logger import get_logger

logger = get_logger("test_discovery")


@dataclass(frozen=True)
class DiscoveredTest:
    """Metadata describing a single discoverable pytest test case."""

    node_id: str
    module: str
    test_class: str
    test_name: str


def list_test_modules() -> List[str]:
    """Return sorted relative test module paths under tests/."""
    cfg = get_config()
    tests_dir = cfg.base_dir / "tests"
    if not tests_dir.exists():
        return []
    return sorted(
        f"tests/{path.name}"
        for path in tests_dir.glob("test_*.py")
        if path.is_file()
    )


def discover_tests(target: str = "tests") -> List[DiscoveredTest]:
    """Run pytest --collect-only -qq to dynamically discover executable tests."""
    cfg = get_config()
    cmd = [sys.executable, "-m", "pytest", target, "--collect-only", "-qq"]
    logger.info("Discovering tests via: %s", " ".join(cmd))

    proc = subprocess.run(
        cmd,
        cwd=str(cfg.base_dir),
        capture_output=True,
        text=True,
        check=False,
    )

    discovered: List[DiscoveredTest] = []
    for raw_line in proc.stdout.splitlines():
        line = raw_line.strip()
        if not line or "::" not in line or line.startswith(("=", "-", "<")):
            continue
        parts = line.split("::")
        module = parts[0].replace("\\", "/")
        test_class = parts[1] if len(parts) == 3 else ""
        test_name = parts[-1]
        discovered.append(
            DiscoveredTest(
                node_id=line.replace("\\", "/"),
                module=module,
                test_class=test_class,
                test_name=test_name,
            )
        )

    logger.info("Discovered %d test cases under '%s'.", len(discovered), target)
    return discovered


def group_tests_by_module(target: str = "tests") -> Dict[str, List[DiscoveredTest]]:
    """Group discovered test cases by module path."""
    grouped: Dict[str, List[DiscoveredTest]] = {}
    for item in discover_tests(target):
        grouped.setdefault(item.module, []).append(item)
    return grouped

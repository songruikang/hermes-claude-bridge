"""Wraps claude -p subprocess calls. No awareness of tasks or tests."""
import os
import subprocess
from dataclasses import dataclass


@dataclass
class ClaudeResult:
    success: bool
    text: str


def run_claude(prompt: str, cwd: str, model: str = "sonnet", timeout: int = 120) -> ClaudeResult:
    env = os.environ.copy()
    env.pop("ANTHROPIC_API_KEY", None)  # ensure subscription auth

    try:
        result = subprocess.run(
            ["claude", "-p", prompt, "--model", model],
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
    except subprocess.TimeoutExpired:
        return ClaudeResult(success=False, text=f"Timeout after {timeout}s")

    if result.returncode != 0:
        return ClaudeResult(success=False, text=result.stderr.strip())

    return ClaudeResult(success=True, text=result.stdout.strip())

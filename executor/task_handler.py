"""Reads task JSON, calls claude_runner, runs tests, writes results back."""
import json
import os
import subprocess
from datetime import datetime, timezone

from executor.claude_runner import run_claude


def _load_config(hermes_root: str) -> dict:
    config_path = os.path.join(hermes_root, ".hermes", "config.json")
    with open(config_path) as f:
        return json.load(f)


def _load_task(hermes_root: str, task_id: str) -> tuple[dict, str]:
    task_path = os.path.join(hermes_root, ".hermes", "tasks", f"{task_id}.json")
    with open(task_path) as f:
        return json.load(f), task_path


def _save_task(task_data: dict, task_path: str) -> None:
    with open(task_path, "w") as f:
        json.dump(task_data, f, indent=2, ensure_ascii=False)


def _resolve_project_path(hermes_root: str, config: dict, project_name: str) -> str:
    project_cfg = config["projects"][project_name]
    path = project_cfg["path"]
    if os.path.isabs(path):
        return path
    return os.path.join(hermes_root, path)


def _run_tests(command: str, cwd: str, timeout: int) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        output = (result.stdout + result.stderr).strip()
        return result.returncode == 0, output
    except subprocess.TimeoutExpired:
        return False, f"Test timeout after {timeout}s"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def handle_task(task_id: str, hermes_root: str) -> None:
    config = _load_config(hermes_root)
    task, task_path = _load_task(hermes_root, task_id)

    project_path = _resolve_project_path(hermes_root, config, task["project"])
    model = task.get("model") or config["defaults"]["model"]
    timeout = config["defaults"]["timeout"]

    # Mark running
    task["status"] = "running"
    _save_task(task, task_path)

    started_at = _now()

    # Call Claude Code
    claude_result = run_claude(
        prompt=task["prompt"],
        cwd=project_path,
        model=model,
        timeout=timeout,
    )

    execution = {
        "started_at": started_at,
        "finished_at": None,
        "claude_output": claude_result.text,
        "test_passed": None,
        "test_output": None,
        "status": None,
    }

    if not claude_result.success:
        execution["finished_at"] = _now()
        execution["status"] = "claude_failed"
        task["status"] = "failed"
        task["execution"] = execution
        _save_task(task, task_path)
        return

    # Run tests if enabled
    test_cfg = task.get("test", {})
    test_enabled = test_cfg.get("enabled", config["defaults"]["test_enabled"])

    if test_enabled:
        test_command = test_cfg.get("command") or config["projects"][task["project"]]["test_command"]
        passed, test_output = _run_tests(test_command, project_path, timeout)
        execution["test_passed"] = passed
        execution["test_output"] = test_output
        execution["status"] = "done" if passed else "test_failed"
        task["status"] = "done" if passed else "failed"
    else:
        execution["status"] = "done"
        task["status"] = "done"

    execution["finished_at"] = _now()
    task["execution"] = execution
    _save_task(task, task_path)

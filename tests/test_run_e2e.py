import json
import subprocess
import os

HERMES_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_run_py_executes_task(tmp_path):
    """End-to-end: create a task JSON, run executor/run.py, verify result."""
    hermes_dir = tmp_path / ".hermes"
    hermes_dir.mkdir()
    tasks_dir = hermes_dir / "tasks"
    tasks_dir.mkdir()

    project_dir = tmp_path / "demo-project"
    project_dir.mkdir()

    config = {
        "projects": {
            "demo-project": {
                "path": str(project_dir),
                "test_command": "echo 'ok'",
                "default_model": "sonnet",
            }
        },
        "defaults": {"model": "sonnet", "timeout": 30, "test_enabled": True},
    }
    (hermes_dir / "config.json").write_text(json.dumps(config))

    task = {
        "id": "task-e2e",
        "project": "demo-project",
        "granularity": "file",
        "prompt": "respond with exactly: hello from e2e test",
        "model": "sonnet",
        "status": "pending",
        "created_at": "2026-04-21T00:00:00",
        "result": None,
        "test": {"enabled": True, "command": "echo 'tests ok'"},
        "execution": None,
    }
    task_file = tasks_dir / "task-e2e.json"
    task_file.write_text(json.dumps(task))

    run_py = os.path.join(HERMES_ROOT, "executor", "run.py")
    result = subprocess.run(
        ["python3", run_py, "task-e2e", "--hermes-root", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, f"run.py failed: {result.stderr}"

    updated = json.loads(task_file.read_text())
    assert updated["status"] == "done"
    assert updated["execution"]["status"] == "done"
    assert updated["execution"]["claude_output"] != ""
    assert updated["execution"]["test_passed"] is True


def test_run_py_missing_task_id():
    run_py = os.path.join(HERMES_ROOT, "executor", "run.py")
    result = subprocess.run(
        ["python3", run_py],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode != 0

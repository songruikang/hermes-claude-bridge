import json
import os
from unittest.mock import patch
from executor.claude_runner import ClaudeResult
from executor.task_handler import handle_task

HERMES_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _write_task(tmp_path, task_data):
    tasks_dir = tmp_path / ".hermes" / "tasks"
    tasks_dir.mkdir(parents=True)
    task_file = tasks_dir / f"{task_data['id']}.json"
    task_file.write_text(json.dumps(task_data))
    return task_file


def _make_config(tmp_path, project_path):
    hermes_dir = tmp_path / ".hermes"
    hermes_dir.mkdir(exist_ok=True)
    config = {
        "projects": {
            "test-project": {
                "path": str(project_path),
                "test_command": "echo 'tests passed'",
                "default_model": "sonnet",
            }
        },
        "defaults": {"model": "sonnet", "timeout": 120, "test_enabled": True},
    }
    config_file = hermes_dir / "config.json"
    config_file.write_text(json.dumps(config))
    return config_file


def test_handle_task_success_with_tests(tmp_path):
    project_dir = tmp_path / "test-project"
    project_dir.mkdir()
    _make_config(tmp_path, project_dir)

    task_data = {
        "id": "task-001",
        "project": "test-project",
        "granularity": "file",
        "prompt": "create hello.py",
        "model": "sonnet",
        "status": "pending",
        "created_at": "2026-04-21T00:00:00",
        "result": None,
        "test": {"enabled": True, "command": "echo '1 passed'"},
        "execution": None,
    }
    task_file = _write_task(tmp_path, task_data)

    mock_claude = ClaudeResult(success=True, text="Created hello.py")

    with patch("executor.task_handler.run_claude", return_value=mock_claude):
        handle_task(task_id="task-001", hermes_root=str(tmp_path))

    result = json.loads(task_file.read_text())
    assert result["status"] == "done"
    assert result["execution"]["status"] == "done"
    assert result["execution"]["claude_output"] == "Created hello.py"
    assert result["execution"]["test_passed"] is True
    assert "1 passed" in result["execution"]["test_output"]
    assert result["execution"]["started_at"] is not None
    assert result["execution"]["finished_at"] is not None


def test_handle_task_claude_failure(tmp_path):
    project_dir = tmp_path / "test-project"
    project_dir.mkdir()
    _make_config(tmp_path, project_dir)

    task_data = {
        "id": "task-002",
        "project": "test-project",
        "granularity": "file",
        "prompt": "do something",
        "model": "sonnet",
        "status": "pending",
        "created_at": "2026-04-21T00:00:00",
        "result": None,
        "test": {"enabled": True, "command": "echo '1 passed'"},
        "execution": None,
    }
    task_file = _write_task(tmp_path, task_data)

    mock_claude = ClaudeResult(success=False, text="API error")

    with patch("executor.task_handler.run_claude", return_value=mock_claude):
        handle_task(task_id="task-002", hermes_root=str(tmp_path))

    result = json.loads(task_file.read_text())
    assert result["status"] == "failed"
    assert result["execution"]["status"] == "claude_failed"
    assert result["execution"]["claude_output"] == "API error"
    assert result["execution"]["test_passed"] is None
    assert result["execution"]["test_output"] is None


def test_handle_task_test_failure(tmp_path):
    project_dir = tmp_path / "test-project"
    project_dir.mkdir()
    _make_config(tmp_path, project_dir)

    task_data = {
        "id": "task-003",
        "project": "test-project",
        "granularity": "file",
        "prompt": "write buggy code",
        "model": "sonnet",
        "status": "pending",
        "created_at": "2026-04-21T00:00:00",
        "result": None,
        "test": {"enabled": True, "command": "exit 1"},
        "execution": None,
    }
    task_file = _write_task(tmp_path, task_data)

    mock_claude = ClaudeResult(success=True, text="Created buggy.py")

    with patch("executor.task_handler.run_claude", return_value=mock_claude):
        handle_task(task_id="task-003", hermes_root=str(tmp_path))

    result = json.loads(task_file.read_text())
    assert result["status"] == "failed"
    assert result["execution"]["status"] == "test_failed"
    assert result["execution"]["test_passed"] is False


def test_handle_task_tests_disabled(tmp_path):
    project_dir = tmp_path / "test-project"
    project_dir.mkdir()
    _make_config(tmp_path, project_dir)

    task_data = {
        "id": "task-004",
        "project": "test-project",
        "granularity": "file",
        "prompt": "quick fix",
        "model": "sonnet",
        "status": "pending",
        "created_at": "2026-04-21T00:00:00",
        "result": None,
        "test": {"enabled": False},
        "execution": None,
    }
    task_file = _write_task(tmp_path, task_data)

    mock_claude = ClaudeResult(success=True, text="Fixed it")

    with patch("executor.task_handler.run_claude", return_value=mock_claude):
        handle_task(task_id="task-004", hermes_root=str(tmp_path))

    result = json.loads(task_file.read_text())
    assert result["status"] == "done"
    assert result["execution"]["status"] == "done"
    assert result["execution"]["test_passed"] is None
    assert result["execution"]["test_output"] is None

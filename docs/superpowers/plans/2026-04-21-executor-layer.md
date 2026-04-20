# Executor Layer Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the executor layer that lets Hermes control Claude Code through a file-based task protocol.

**Architecture:** Hermes writes task JSON files to `.hermes/tasks/`. The executor reads a task, calls `claude -p` in the target project directory, runs the project's test suite, and writes execution results back to the same JSON file. Hermes reads the results and decides next steps.

**Tech Stack:** Python 3.11+, subprocess (claude CLI), JSON, pytest

**Spec:** `docs/superpowers/specs/2026-04-20-executor-layer-design.md`

---

## File Structure

| File | Responsibility |
|------|----------------|
| `executor/__init__.py` | Package marker |
| `executor/claude_runner.py` | Wraps `claude -p` subprocess call. Input: prompt, cwd, model, timeout. Output: text or error. |
| `executor/task_handler.py` | Reads task JSON → resolves project path → calls claude_runner → runs tests → writes results back |
| `executor/run.py` | CLI entry point: `python executor/run.py <task-id>` |
| `.hermes/config.json` | Project registry and default settings |
| `.hermes/tasks/` | Task file directory |
| `tests/test_claude_runner.py` | Tests for claude_runner (mocked subprocess) |
| `tests/test_task_handler.py` | Tests for task_handler (mocked claude_runner, real file I/O on tmp dir) |
| `tests/test_run_e2e.py` | End-to-end test: write task JSON → run.py → verify result JSON |

---

### Task 1: Project scaffolding and config

**Files:**
- Create: `executor/__init__.py`
- Create: `.hermes/config.json`
- Create: `.hermes/tasks/.gitkeep`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p executor tests .hermes/tasks
```

- [ ] **Step 2: Create executor package marker**

Create `executor/__init__.py`:

```python
```

(Empty file, just marks the package.)

- [ ] **Step 3: Create tests package marker**

Create `tests/__init__.py`:

```python
```

- [ ] **Step 4: Create .hermes/config.json**

```json
{
  "projects": {
    "travel-agent": {
      "path": "projects/travel-agent",
      "test_command": "pytest tests/ -x -q",
      "default_model": "sonnet"
    }
  },
  "defaults": {
    "model": "sonnet",
    "timeout": 120,
    "test_enabled": true
  }
}
```

- [ ] **Step 5: Create .hermes/tasks/.gitkeep**

Empty file to ensure git tracks the empty directory.

- [ ] **Step 6: Commit**

```bash
git add executor/__init__.py tests/__init__.py .hermes/config.json .hermes/tasks/.gitkeep
git commit -m "scaffold: executor package, config, and task directory"
```

---

### Task 2: claude_runner module

**Files:**
- Create: `executor/claude_runner.py`
- Create: `tests/test_claude_runner.py`

- [ ] **Step 1: Write failing test — successful call**

Create `tests/test_claude_runner.py`:

```python
from unittest.mock import patch, MagicMock
from executor.claude_runner import run_claude


def test_run_claude_returns_stdout_on_success():
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "Hello from Claude\n"
    mock_result.stderr = ""

    with patch("subprocess.run", return_value=mock_result) as mock_run:
        output = run_claude(prompt="say hello", cwd="/tmp", model="sonnet")

    assert output.success is True
    assert output.text == "Hello from Claude"
    call_args = mock_run.call_args
    assert "claude" in call_args.args[0][0]
    assert "-p" in call_args.args[0]
    assert "say hello" in call_args.args[0]
    assert "--model" in call_args.args[0]
    assert "sonnet" in call_args.args[0]
    # ANTHROPIC_API_KEY should be removed from env
    env = call_args.kwargs["env"]
    assert "ANTHROPIC_API_KEY" not in env
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_claude_runner.py::test_run_claude_returns_stdout_on_success -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'executor.claude_runner'`

- [ ] **Step 3: Write failing test — non-zero exit code**

Append to `tests/test_claude_runner.py`:

```python
def test_run_claude_returns_error_on_failure():
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stdout = ""
    mock_result.stderr = "Error: something went wrong"

    with patch("subprocess.run", return_value=mock_result):
        output = run_claude(prompt="bad prompt", cwd="/tmp", model="sonnet")

    assert output.success is False
    assert "something went wrong" in output.text
```

- [ ] **Step 4: Write failing test — timeout**

Append to `tests/test_claude_runner.py`:

```python
import subprocess


def test_run_claude_returns_error_on_timeout():
    with patch("subprocess.run", side_effect=subprocess.TimeoutExpired(cmd="claude", timeout=120)):
        output = run_claude(prompt="slow prompt", cwd="/tmp", model="sonnet", timeout=120)

    assert output.success is False
    assert "timeout" in output.text.lower()
```

- [ ] **Step 5: Implement claude_runner.py**

Create `executor/claude_runner.py`:

```python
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
```

- [ ] **Step 6: Run all tests to verify they pass**

Run: `pytest tests/test_claude_runner.py -v`
Expected: 3 passed

- [ ] **Step 7: Commit**

```bash
git add executor/claude_runner.py tests/test_claude_runner.py
git commit -m "feat: claude_runner module — wraps claude -p with timeout and env cleanup"
```

---

### Task 3: task_handler module

**Files:**
- Create: `executor/task_handler.py`
- Create: `tests/test_task_handler.py`

- [ ] **Step 1: Write failing test — successful execution with tests passing**

Create `tests/test_task_handler.py`:

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_task_handler.py::test_handle_task_success_with_tests -v`
Expected: FAIL — `ModuleNotFoundError: No module named 'executor.task_handler'`

- [ ] **Step 3: Write failing test — claude fails**

Append to `tests/test_task_handler.py`:

```python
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
    # tests should not run when claude fails
    assert result["execution"]["test_passed"] is None
    assert result["execution"]["test_output"] is None
```

- [ ] **Step 4: Write failing test — tests fail after successful claude call**

Append to `tests/test_task_handler.py`:

```python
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
```

- [ ] **Step 5: Write failing test — tests disabled**

Append to `tests/test_task_handler.py`:

```python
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
```

- [ ] **Step 6: Implement task_handler.py**

Create `executor/task_handler.py`:

```python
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
```

- [ ] **Step 7: Run all tests to verify they pass**

Run: `pytest tests/test_task_handler.py -v`
Expected: 4 passed

- [ ] **Step 8: Commit**

```bash
git add executor/task_handler.py tests/test_task_handler.py
git commit -m "feat: task_handler module — reads task, calls claude, runs tests, writes results"
```

---

### Task 4: CLI entry point (run.py)

**Files:**
- Create: `executor/run.py`
- Create: `tests/test_run_e2e.py`

- [ ] **Step 1: Write failing test — CLI invocation**

Create `tests/test_run_e2e.py`:

```python
import json
import subprocess
import os

HERMES_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_run_py_executes_task(tmp_path):
    """End-to-end: create a task JSON, run executor/run.py, verify result."""
    # Setup config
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_run_e2e.py::test_run_py_missing_task_id -v`
Expected: FAIL — file not found or non-zero exit

- [ ] **Step 3: Implement run.py**

Create `executor/run.py`:

```python
"""CLI entry point: python executor/run.py <task-id> [--hermes-root <path>]"""
import argparse
import os
import sys

# Allow running as script from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from executor.task_handler import handle_task


def main():
    parser = argparse.ArgumentParser(description="Execute a Hermes task via Claude Code")
    parser.add_argument("task_id", help="Task ID (e.g. task-001)")
    parser.add_argument(
        "--hermes-root",
        default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        help="Hermes root directory (default: parent of executor/)",
    )
    args = parser.parse_args()

    task_file = os.path.join(args.hermes_root, ".hermes", "tasks", f"{args.task_id}.json")
    if not os.path.exists(task_file):
        print(f"Task file not found: {task_file}", file=sys.stderr)
        sys.exit(1)

    print(f"Executing task: {args.task_id}")
    handle_task(task_id=args.task_id, hermes_root=args.hermes_root)
    print(f"Task completed. Results written to: {task_file}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run missing-task-id test to verify it passes**

Run: `pytest tests/test_run_e2e.py::test_run_py_missing_task_id -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add executor/run.py tests/test_run_e2e.py
git commit -m "feat: run.py CLI entry point for task execution"
```

---

### Task 5: End-to-end test with real Claude Code call

**Files:**
- Modify: `tests/test_run_e2e.py`

Note: `test_run_py_executes_task` from Task 4 already does a real `claude -p` call. This task runs that test to verify the full chain works end-to-end.

- [ ] **Step 1: Run the e2e test**

Run: `pytest tests/test_run_e2e.py::test_run_py_executes_task -v --timeout=120`
Expected: PASS — claude responds, test command echoes ok, task JSON shows status "done"

If it fails due to Claude auth issues, verify `unset ANTHROPIC_API_KEY` was done in the shell environment.

- [ ] **Step 2: Manual smoke test**

Create a real task file and run it manually:

```bash
cat > .hermes/tasks/task-smoke.json << 'EOF'
{
  "id": "task-smoke",
  "project": "travel-agent",
  "granularity": "file",
  "prompt": "Read app/main.py and describe what it does in one sentence",
  "model": "sonnet",
  "status": "pending",
  "created_at": "2026-04-21T00:30:00",
  "result": null,
  "test": {"enabled": false},
  "execution": null
}
EOF
python3 executor/run.py task-smoke
cat .hermes/tasks/task-smoke.json
```

Verify: task JSON shows `status: "done"`, `execution.claude_output` contains a description of main.py.

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "test: verify end-to-end executor chain with real Claude Code call"
```

---

### Task 6: Clean up and finalize

**Files:**
- Delete: `test_claude_call.py` (superseded by executor/)
- Modify: `docs/status.md`
- Create: `.gitignore`

- [ ] **Step 1: Delete obsolete test script**

```bash
rm test_claude_call.py
```

- [ ] **Step 2: Create .gitignore**

Create `.gitignore`:

```
__pycache__/
*.pyc
.pytest_cache/
projects/
.hermes/tasks/task-smoke.json
```

Note: `projects/` is excluded because each project has its own git repo.

- [ ] **Step 3: Update docs/status.md**

Update the checklist in `docs/status.md` to mark executor tasks as completed:

```markdown
- [x] 实现 executor 三个模块（claude_runner / task_handler / run.py）
- [x] 端到端验证：Hermes 写任务 → executor 执行 → 结果回写
- [x] 建立 .hermes/config.json 和示例任务
```

- [ ] **Step 4: Commit**

```bash
git add .gitignore docs/status.md
git rm test_claude_call.py
git commit -m "chore: clean up obsolete files, add gitignore, update status"
```

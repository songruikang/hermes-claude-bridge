# Hermes Executor Layer Design

## Overview

Hermes (GPT-driven) acts as the brain — intent understanding, task planning, research, visualization. Claude Code acts as the hands — code execution. The executor layer is the bridge: it reads task files written by Hermes, calls `claude -p` to execute them, runs tests, and writes results back for Hermes to review.

## Architecture

```
Hermes writes task JSON (status: pending)
  → Hermes calls: python executor/run.py <task-id>
    → task_handler reads task
    → claude_runner calls claude -p
    → task_handler runs pytest
    → task_handler writes results back to task JSON
  → Hermes reads task JSON, reviews execution results, decides next step
```

## Directory Structure

```
Hermes/
├── .hermes/
│   ├── config.json          # Global config (project registry, model strategy)
│   └── tasks/               # Task files
│       └── task-001.json
├── executor/
│   ├── claude_runner.py     # Wraps claude -p calls
│   ├── task_handler.py      # Read task → execute → test → write results
│   └── run.py               # CLI entry point
├── travel-agent/            # Existing project
└── ...
```

## Task File Format

Location: `.hermes/tasks/<task-id>.json`

```json
{
  "id": "task-001",
  "project": "travel-agent",
  "granularity": "file",
  "prompt": "具体的编码指令",
  "model": "sonnet",
  "status": "pending",
  "created_at": "2026-04-20T23:30:00",
  "result": null,
  "test": {
    "enabled": true,
    "command": "pytest tests/ -x -q"
  },
  "execution": null
}
```

### Fields

| Field | Description |
|-------|-------------|
| `id` | Unique task identifier |
| `project` | Project name, maps to config.json for path resolution |
| `granularity` | `file` (default, specific file-level instruction) or `feature` (broader scope) |
| `prompt` | The instruction sent to Claude Code via `claude -p` |
| `model` | `sonnet` (default, fast/cheap) or `opus` (complex tasks) |
| `status` | `pending` → `running` → `done` / `failed` |
| `test.enabled` | Whether to run tests after execution |
| `test.command` | Test command, overrides project default if set |
| `execution` | Written by executor after completion |

### Execution Result (written by executor)

Success:
```json
{
  "execution": {
    "started_at": "2026-04-20T23:30:05",
    "finished_at": "2026-04-20T23:30:42",
    "claude_output": "...",
    "test_passed": true,
    "test_output": "3 passed in 0.5s",
    "status": "done"
  }
}
```

Failure:
```json
{
  "execution": {
    "started_at": "...",
    "finished_at": "...",
    "claude_output": "...",
    "test_passed": false,
    "test_output": "FAILED ...",
    "status": "test_failed"
  }
}
```

## Config File

Location: `.hermes/config.json`

```json
{
  "projects": {
    "travel-agent": {
      "path": "travel-agent",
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

- `projects`: registry of managed projects with relative paths (relative to Hermes root)
- `defaults`: fallback values when task file doesn't specify

## Module Responsibilities

### claude_runner.py

Single responsibility: call `claude -p`, return output.

- Input: prompt, cwd, model, timeout
- Output: claude's text output (or error message)
- Clears invalid `ANTHROPIC_API_KEY` from env to ensure subscription auth
- No awareness of tasks or tests

### task_handler.py

Orchestrates the execution flow:

1. Read task JSON
2. Resolve project path from config
3. Call claude_runner with prompt
4. If test.enabled, run test command in project directory
5. Write execution results back to task JSON
6. Update status (done / failed)

No retries, no decisions — Hermes reviews results and decides.

### run.py

CLI entry point:

```bash
python executor/run.py task-001
```

Reads `.hermes/tasks/task-001.json`, hands to task_handler, exits.

## Design Decisions

1. **File-based protocol**: tasks are JSON files. Any frontend (WeChat, Web UI, CLI) can read/write them.
2. **No retry logic in executor**: Hermes (GPT) makes all retry/adjust decisions.
3. **Default file-level granularity**: reduces token cost, Hermes does the planning.
4. **Model selection per task**: sonnet for routine coding, opus for complex logic.
5. **Test-then-report**: executor runs tests but doesn't act on failures, just reports.

## Future Evolution

- **A → B → C**: Currently on-demand trigger (B). Add file watcher for real-time (A), or batch runner for queue (C).
- **MCP Server**: Wrap executor as MCP server for standardized protocol.
- **WeChat / Web UI**: Read `.hermes/tasks/` for visualization, write tasks for submission.

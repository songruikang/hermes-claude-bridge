from unittest.mock import patch, MagicMock
from executor.claude_runner import run_claude, _build_scoped_prompt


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
    sent_prompt = call_args.args[0][2]
    assert "say hello" in sent_prompt
    assert "当前工作目录（唯一允许修改的范围）: /tmp" in sent_prompt
    assert "--model" in call_args.args[0]
    assert "sonnet" in call_args.args[0]
    env = call_args.kwargs["env"]
    assert "ANTHROPIC_API_KEY" not in env


def test_run_claude_returns_error_on_failure():
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stdout = ""
    mock_result.stderr = "Error: something went wrong"

    with patch("subprocess.run", return_value=mock_result):
        output = run_claude(prompt="bad prompt", cwd="/tmp", model="sonnet")

    assert output.success is False
    assert "something went wrong" in output.text


import subprocess


def test_run_claude_returns_error_on_timeout():
    with patch("subprocess.run", side_effect=subprocess.TimeoutExpired(cmd="claude", timeout=120)):
        output = run_claude(prompt="slow prompt", cwd="/tmp", model="sonnet", timeout=120)

    assert output.success is False
    assert "timeout" in output.text.lower()


def test_build_scoped_prompt_includes_scope_rules_and_original_prompt():
    scoped_prompt = _build_scoped_prompt(prompt="implement feature x", cwd="/repo/project")

    assert "当前工作目录（唯一允许修改的范围）: /repo/project" in scoped_prompt
    assert "只能修改当前工作目录及其子目录下的文件" in scoped_prompt
    assert scoped_prompt.rstrip().endswith("implement feature x")

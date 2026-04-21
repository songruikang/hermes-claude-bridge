import os
from unittest.mock import MagicMock, patch

from executor.claude_runner import run_claude


def test_run_claude_removes_subscription_auth_token_from_subprocess_env():
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "ok\n"
    mock_result.stderr = ""

    with patch.dict(os.environ, {"ANTHROPIC_AUTH_TOKEN": "token-value"}, clear=False):
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            output = run_claude(prompt="say hello", cwd="/tmp", model="sonnet")

    assert output.success is True
    env = mock_run.call_args.kwargs["env"]
    assert "ANTHROPIC_AUTH_TOKEN" not in env

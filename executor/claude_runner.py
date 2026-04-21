"""Wraps claude -p subprocess calls. No awareness of tasks or tests."""
import os
import subprocess
from dataclasses import dataclass


SCOPE_GUARD_PREFIX = """你正在一个受控的项目执行环境中工作。
当前工作目录（唯一允许修改的范围）: {cwd}

硬性约束：
1. 只能修改当前工作目录及其子目录下的文件。
2. 禁止修改当前工作目录之外的任何文件。
3. 禁止修改 executor/、.hermes/、其他 project 目录，除非任务明确授权且这些路径位于当前工作目录内。
4. 如发现需求涉及当前工作目录之外的文件，不要继续修改，直接在结果中说明约束冲突。
5. 完成后请明确列出：修改了哪些文件、运行了哪些测试、还有什么风险。

下面是任务本体：
"""


@dataclass
class ClaudeResult:
    success: bool
    text: str



def _build_scoped_prompt(prompt: str, cwd: str) -> str:
    return f"{SCOPE_GUARD_PREFIX.format(cwd=cwd)}\n{prompt}"



def run_claude(prompt: str, cwd: str, model: str = "sonnet", timeout: int = 120) -> ClaudeResult:
    env = os.environ.copy()
    env.pop("ANTHROPIC_API_KEY", None)
    env.pop("ANTHROPIC_AUTH_TOKEN", None)  # let Claude CLI use local Max subscription session instead of injected env token
    scoped_prompt = _build_scoped_prompt(prompt, cwd)

    try:
        result = subprocess.run(
            ["claude", "-p", scoped_prompt, "--model", model],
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

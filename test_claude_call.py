"""最小示例：通过 subprocess 调用 claude -p"""
import subprocess
import os
import sys


def call_claude(prompt: str, cwd: str = ".", model: str = "sonnet") -> str:
    env = os.environ.copy()
    env.pop("ANTHROPIC_API_KEY", None)  # 清掉无效 key，走订阅认证

    result = subprocess.run(
        ["claude", "-p", prompt, "--model", model],
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=120,
        env=env,
    )
    if result.returncode != 0:
        print(f"stderr: {result.stderr}", file=sys.stderr)
        return None
    return result.stdout.strip()


if __name__ == "__main__":
    prompt = sys.argv[1] if len(sys.argv) > 1 else "用一句话介绍你自己"
    print(f">>> 发送: {prompt}")
    resp = call_claude(prompt)
    if resp:
        print(f"<<< 响应: {resp}")
    else:
        print("调用失败")

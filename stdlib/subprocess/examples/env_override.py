"""env：向子进程注入环境变量（如 TOOL_TOKEN），与 os.environ 隔离拷贝。"""
import os
import subprocess
import sys


def main() -> None:
    env = os.environ.copy()
    env["AGENT_TOOL_MODE"] = "dry-run"
    proc = subprocess.run(
        [sys.executable, "-c", "import os; print(os.environ.get('AGENT_TOOL_MODE', ''))"],
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    print("子进程看到:", proc.stdout.strip())
    assert proc.stdout.strip() == "dry-run"
    print("PASS")


if __name__ == "__main__":
    main()

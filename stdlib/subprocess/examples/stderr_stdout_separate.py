"""分别捕获 stdout 与 stderr，便于 Agent 日志分区。"""
import subprocess
import sys


def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-c", "import sys; print('OUT'); print('ERR', file=sys.stderr)"],
        capture_output=True,
        text=True,
    )
    print("stdout=", proc.stdout.strip(), "stderr=", proc.stderr.strip())
    assert proc.stdout.strip() == "OUT" and proc.stderr.strip() == "ERR"
    print("PASS")


if __name__ == "__main__":
    main()

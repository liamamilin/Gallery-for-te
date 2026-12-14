"""subprocess.run：捕获 python -c 的 stdout。"""
import subprocess
import sys


def main() -> None:
    proc = subprocess.run(
        [sys.executable, "-c", "print('tool-ok')"],
        capture_output=True,
        text=True,
        check=True,
    )
    print("returncode:", proc.returncode)
    print("stdout:", proc.stdout.strip())
    assert proc.returncode == 0 and proc.stdout.strip() == "tool-ok"
    print("PASS")


if __name__ == "__main__":
    main()

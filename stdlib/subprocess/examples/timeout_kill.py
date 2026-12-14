"""timeout：超时抛 TimeoutExpired 并杀死子进程。"""
import subprocess
import sys


def main() -> None:
    try:
        subprocess.run(
            [sys.executable, "-c", "import time; time.sleep(5)"],
            timeout=0.2,
            capture_output=True,
        )
    except subprocess.TimeoutExpired as e:
        print("超时秒数:", e.timeout)
        assert e.timeout == 0.2
    else:
        raise AssertionError("应超时")
    print("PASS")


if __name__ == "__main__":
    main()

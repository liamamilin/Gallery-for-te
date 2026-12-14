"""check=True：非零退出抛 CalledProcessError，可读 stderr。"""
import subprocess
import sys


def main() -> None:
    try:
        subprocess.run(
            [sys.executable, "-c", "import sys; print('boom', file=sys.stderr); sys.exit(3)"],
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print("returncode:", e.returncode)
        print("stderr:", e.stderr.strip())
        assert e.returncode == 3 and "boom" in e.stderr
    else:
        raise AssertionError("应抛 CalledProcessError")
    print("PASS")


if __name__ == "__main__":
    main()

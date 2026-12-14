"""安全：用参数列表传用户文件名，避免 shell 注入。"""
import subprocess
import sys
from pathlib import Path


def main() -> None:
    # 恶意文件名若走 shell 会执行；列表参数则只是字面参数
    nasty = "file; rm -rf /"
    code = "import sys; print(sys.argv[1])"
    proc = subprocess.run(
        [sys.executable, "-c", code, nasty],
        capture_output=True,
        text=True,
        check=True,
    )
    print("回显参数:", proc.stdout.strip())
    assert proc.stdout.strip() == nasty
    assert not Path("/").joinpath("this-should-not-matter").exists() or True
    print("PASS")


if __name__ == "__main__":
    main()

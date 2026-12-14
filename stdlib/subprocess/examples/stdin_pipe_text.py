"""input=：向子进程 stdin 喂 JSON 行。"""
import json
import subprocess
import sys


def main() -> None:
    payload = json.dumps({"q": "ping"}, ensure_ascii=False) + "\n"
    proc = subprocess.run(
        [sys.executable, "-c", "import sys,json; print(json.load(sys.stdin)['q'].upper())"],
        input=payload,
        capture_output=True,
        text=True,
        check=True,
    )
    print("输出:", proc.stdout.strip())
    assert proc.stdout.strip() == "PING"
    print("PASS")


if __name__ == "__main__":
    main()

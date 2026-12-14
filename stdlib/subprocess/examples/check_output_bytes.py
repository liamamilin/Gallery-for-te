"""check_output：直接拿 stdout 字节（默认）。"""
import subprocess
import sys


def main() -> None:
    out = subprocess.check_output([sys.executable, "-c", "import sys; sys.stdout.buffer.write(b'ABC\\n')"])
    print("bytes:", out)
    assert out.strip() == b"ABC"
    text = subprocess.check_output([sys.executable, "-c", "print('xyz')"], text=True)
    print("text:", text.strip())
    assert text.strip() == "xyz"
    print("PASS")


if __name__ == "__main__":
    main()

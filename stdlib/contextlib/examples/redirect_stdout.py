"""redirect_stdout 捕获输出。"""
import io
from contextlib import redirect_stdout

def main() -> None:
    buf = io.StringIO()
    with redirect_stdout(buf):
        print("hello", end="")
    print(buf.getvalue())
    assert buf.getvalue() == "hello"
    print("PASS")

if __name__ == "__main__":
    main()


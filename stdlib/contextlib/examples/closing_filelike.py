"""closing 包装。"""
from contextlib import closing

class Handle:
    def __init__(self):
        self.closed = False
    def close(self):
        self.closed = True

def main() -> None:
    h = Handle()
    with closing(h) as x:
        assert x is h
    print(f"closed={h.closed}")
    assert h.closed
    print("PASS")

if __name__ == "__main__":
    main()


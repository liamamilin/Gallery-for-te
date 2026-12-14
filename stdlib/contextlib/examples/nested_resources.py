"""嵌套 with。"""
from contextlib import contextmanager

events = []

@contextmanager
def res(name: str):
    events.append(f"in-{name}")
    try:
        yield
    finally:
        events.append(f"out-{name}")

def main() -> None:
    with res("a"):
        with res("b"):
            pass
    print(events)
    assert events == ["in-a", "in-b", "out-b", "out-a"]
    print("PASS")

if __name__ == "__main__":
    main()


"""@contextmanager 生成器。"""
from contextlib import contextmanager

events = []

@contextmanager
def demo():
    events.append("enter")
    try:
        yield
    finally:
        events.append("exit")

def main() -> None:
    with demo():
        events.append("body")
    print(events)
    assert events == ["enter", "body", "exit"]
    print("PASS")

if __name__ == "__main__":
    main()


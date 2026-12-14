"""ExitStack 动态上下文。"""
from contextlib import ExitStack, contextmanager

closes = []

@contextmanager
def res(name: str):
    try:
        yield name
    finally:
        closes.append(name)

def main() -> None:
    with ExitStack() as stack:
        for n in ["a", "b"]:
            stack.enter_context(res(n))
    print(f"closes={closes}")
    assert closes == ["b", "a"]
    print("PASS")

if __name__ == "__main__":
    main()


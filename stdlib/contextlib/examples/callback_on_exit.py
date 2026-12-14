"""ExitStack.callback 清理。"""
from contextlib import ExitStack

def main() -> None:
    log = []
    with ExitStack() as stack:
        stack.callback(log.append, "early")
        stack.callback(log.append, "late")
    print(log)
    assert log == ["late", "early"]
    print("PASS")

if __name__ == "__main__":
    main()


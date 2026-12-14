"""具名 Logger 层级：agent.tools 传播到 agent。"""
import logging
import sys


def main() -> None:
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)
    logging.basicConfig(level=logging.INFO, format="%(name)s|%(message)s", stream=sys.stdout, force=True)
    parent = logging.getLogger("agent")
    child = logging.getLogger("agent.tools")
    child.info("tool=search")
    parent.info("turn=1")
    assert child.parent is parent
    print("PASS")


if __name__ == "__main__":
    main()

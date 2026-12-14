"""logger.exception：自动附带堆栈，便于工具失败排查。"""
import logging
import sys
from io import StringIO


def main() -> None:
    buf = StringIO()
    log = logging.getLogger("agent.exc")
    log.handlers.clear()
    log.setLevel(logging.ERROR)
    log.propagate = False
    h = logging.StreamHandler(buf)
    h.setFormatter(logging.Formatter("%(levelname)s %(message)s"))
    log.addHandler(h)
    try:
        raise ValueError("bad tool args")
    except ValueError:
        log.exception("tool failed")
    text = buf.getvalue()
    print(text)
    assert "bad tool args" in text and "Traceback" in text
    print("PASS")


if __name__ == "__main__":
    main()

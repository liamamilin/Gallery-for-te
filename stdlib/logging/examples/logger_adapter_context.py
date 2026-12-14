"""LoggerAdapter：为整段会话绑定 session_id。"""
import logging
import sys


def main() -> None:
    base = logging.getLogger("agent.session")
    base.handlers.clear()
    base.setLevel(logging.INFO)
    base.propagate = False
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("%(session_id)s %(message)s"))
    base.addHandler(h)
    log = logging.LoggerAdapter(base, {"session_id": "sess-42"})
    log.info("user_msg received")
    print("PASS")


if __name__ == "__main__":
    main()

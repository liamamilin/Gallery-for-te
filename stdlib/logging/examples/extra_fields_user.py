"""extra=：单条日志附加 user_id / span 字段（需 Formatter 声明）。"""
import logging
import sys


def main() -> None:
    log = logging.getLogger("agent.extra")
    log.handlers.clear()
    log.setLevel(logging.INFO)
    log.propagate = False
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("%(user_id)s %(message)s"))
    log.addHandler(h)
    log.info("quota check", extra={"user_id": "u-9"})
    print("PASS")


if __name__ == "__main__":
    main()

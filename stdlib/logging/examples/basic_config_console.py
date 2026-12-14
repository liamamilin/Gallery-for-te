"""logging.basicConfig：控制台 INFO 日志。"""
import logging
import sys


def main() -> None:
    # 强制重置根 logger，保证案例可重复跑
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
        stream=sys.stdout,
        force=True,
    )
    log = logging.getLogger("agent")
    log.info("session start")
    log.debug("hidden")
    print("PASS")


if __name__ == "__main__":
    main()

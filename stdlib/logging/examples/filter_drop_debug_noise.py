"""Filter：丢弃含 noise= 的调试噪声，保留业务日志。"""
import logging
import sys


class DropNoise(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return "noise=" not in record.getMessage()


def main() -> None:
    log = logging.getLogger("agent.filter")
    log.handlers.clear()
    log.setLevel(logging.DEBUG)
    log.propagate = False
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(logging.Formatter("%(message)s"))
    h.addFilter(DropNoise())
    log.addHandler(h)
    log.debug("noise=token_stream")
    log.info("tool_result ok")
    print("PASS")


if __name__ == "__main__":
    main()

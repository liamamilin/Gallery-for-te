"""RotatingFileHandler：写入并触发轮转的小文件日志。"""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    log_dir = root / "fixtures" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    path = log_dir / "agent.log"
    if path.exists():
        path.unlink()
    for bak in log_dir.glob("agent.log.*"):
        bak.unlink()

    logger = logging.getLogger("agent.file")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    logger.propagate = False
    handler = RotatingFileHandler(path, maxBytes=200, backupCount=2, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    for i in range(20):
        logger.info("x" * 30 + f"-{i}")
    handler.close()
    files = sorted(p.name for p in log_dir.glob("agent.log*"))
    print("files:", files)
    assert path.exists() and len(files) >= 2
    print("PASS")


if __name__ == "__main__":
    main()

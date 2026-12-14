"""dictConfig：一次性配置 console + 文件两路 Handler。"""
import logging
import logging.config
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out = root / "fixtures" / "dictconfig.log"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"plain": {"format": "%(levelname)s %(message)s"}},
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "formatter": "plain",
                "level": "INFO",
                "stream": "ext://sys.stdout",
            },
            "file": {
                "class": "logging.FileHandler",
                "formatter": "plain",
                "filename": str(out),
                "encoding": "utf-8",
            },
        },
        "loggers": {
            "agent.dict": {
                "handlers": ["console", "file"],
                "level": "INFO",
                "propagate": False,
            }
        },
    }
    logging.config.dictConfig(config)
    log = logging.getLogger("agent.dict")
    log.info("configured")
    assert "configured" in out.read_text(encoding="utf-8")
    print("PASS")


if __name__ == "__main__":
    main()

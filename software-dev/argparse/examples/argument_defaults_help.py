"""ArgumentDefaultsHelpFormatter：帮助文本显示默认值。"""
from __future__ import annotations

import argparse
import io
from contextlib import redirect_stdout


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
        prog="fmt",
    )
    p.add_argument("--retries", type=int, default=3, help="重试次数")
    p.add_argument("--host", default="127.0.0.1", help="主机")
    return p


def main() -> None:
    buf = io.StringIO()
    with redirect_stdout(buf):
        build_parser().print_help()
    help_text = buf.getvalue()
    assert "default:" in help_text or "(default:" in help_text
    assert "3" in help_text and "127.0.0.1" in help_text
    print(help_text.splitlines()[0])
    print("has_defaults=True")
    print("PASS")


if __name__ == "__main__":
    main()

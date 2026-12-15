"""type=Path：把字符串转成 pathlib.Path。"""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("config", type=Path)
    p.add_argument("--out", type=Path, default=Path("out.txt"))
    return p


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        cfg = Path(td) / "app.json"
        cfg.write_text("{}", encoding="utf-8")
        ns = build_parser().parse_args([str(cfg), "--out", str(Path(td) / "result.txt")])
        assert isinstance(ns.config, Path) and ns.config.is_file()
        assert isinstance(ns.out, Path)
        print(f"config={ns.config.name} out={ns.out.name}")
        print("PASS")


if __name__ == "__main__":
    main()

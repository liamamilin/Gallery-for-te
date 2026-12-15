"""Shared helpers for build gallery examples."""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "tiny_pkg"


def prepare_srcdir() -> Path:
    """Copy fixture to a temp dir so builds do not dirty the repo fixture."""
    td = Path(tempfile.mkdtemp(prefix="buildgal-"))
    dst = td / "tiny_pkg"
    shutil.copytree(SRC, dst)
    return dst


def outdir_under(src: Path) -> Path:
    d = src / "dist-out"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    return d

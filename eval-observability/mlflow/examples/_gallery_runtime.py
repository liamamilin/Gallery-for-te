#!/usr/bin/env python3
"""MLflow Gallery：本地 Tracking URI（file store）。

MLflow 3.x 默认禁用 FileStore，需 MLFLOW_ALLOW_FILE_STORE=true。
也可用 MLFLOW_GALLERY_BACKEND=sqlite 切到本地 sqlite 文件库。
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
STORE_DIR = Path(os.getenv("MLFLOW_GALLERY_STORE", FIX / "mlruns"))
SQLITE_PATH = Path(os.getenv("MLFLOW_GALLERY_SQLITE", FIX / "mlflow.db"))


def configure() -> str:
    FIX.mkdir(parents=True, exist_ok=True)
    backend = os.getenv("MLFLOW_GALLERY_BACKEND", "file").lower()
    if backend == "sqlite":
        # 每进程独立库，避免并行/半初始化损坏
        path = Path(os.getenv("MLFLOW_GALLERY_SQLITE", FIX / f"mlflow-{os.getpid()}.db"))
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            path.unlink()
        uri = f"sqlite:///{path.resolve()}"
    else:
        STORE_DIR.mkdir(parents=True, exist_ok=True)
        os.environ["MLFLOW_ALLOW_FILE_STORE"] = "true"
        uri = STORE_DIR.resolve().as_uri()
    os.environ["MLFLOW_TRACKING_URI"] = uri
    import mlflow

    mlflow.set_tracking_uri(uri)
    return uri

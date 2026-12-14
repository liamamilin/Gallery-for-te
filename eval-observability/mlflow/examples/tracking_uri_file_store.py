#!/usr/bin/env python3
"""演示本地 file store Tracking URI（MLflow 3 需 ALLOW_FILE_STORE）。"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import STORE_DIR, configure
import mlflow


def main():
    os.environ["MLFLOW_GALLERY_BACKEND"] = "file"
    uri = configure()
    print("tracking_uri=", uri)
    print("allow_file_store=", os.environ.get("MLFLOW_ALLOW_FILE_STORE"))
    assert uri.startswith("file:")
    assert STORE_DIR.exists()
    assert mlflow.get_tracking_uri().startswith("file:")
    print("OK: 本地 file store Tracking URI 生效")


if __name__ == "__main__":
    main()

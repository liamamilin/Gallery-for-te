#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
import ragas
from ragas.dataset_schema import SingleTurnSample
print("ragas=", getattr(ragas, "__version__", "?"))
print("SingleTurnSample=", SingleTurnSample)
print("OK: ragas 导入成功")

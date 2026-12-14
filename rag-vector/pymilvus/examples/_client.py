"""Shared MilvusClient helper (not a gallery case)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "fixtures" / "milvus_lite.db"


def make_client():
    from pymilvus import MilvusClient

    DB.parent.mkdir(parents=True, exist_ok=True)
    # Milvus Lite: local file URI
    return MilvusClient(uri=str(DB))

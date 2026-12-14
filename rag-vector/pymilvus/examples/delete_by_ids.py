"""按 id 删除实体。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client

NAME = "gallery_delete"


def main() -> None:
    client = make_client()
    if client.has_collection(NAME):
        client.drop_collection(NAME)
    client.create_collection(collection_name=NAME, dimension=2, metric_type="L2")
    client.insert(collection_name=NAME, data=[{"id": i, "vector": [float(i), 0.1]} for i in (1, 2, 3)])
    client.delete(collection_name=NAME, ids=[2])
    rows = client.query(collection_name=NAME, filter="id >= 0", output_fields=["id"])
    ids = sorted(r["id"] for r in rows)
    print("ids=", ids)
    assert 2 not in ids
    print("PASS")


if __name__ == "__main__":
    main()

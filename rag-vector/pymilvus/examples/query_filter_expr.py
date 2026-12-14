"""用 filter 表达式做标量 query。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client

NAME = "gallery_query"


def main() -> None:
    client = make_client()
    if client.has_collection(NAME):
        client.drop_collection(NAME)
    client.create_collection(collection_name=NAME, dimension=2, metric_type="L2")
    client.insert(
        collection_name=NAME,
        data=[
            {"id": 1, "vector": [0.1, 0.1], "color": "red"},
            {"id": 2, "vector": [0.2, 0.2], "color": "blue"},
            {"id": 3, "vector": [0.3, 0.3], "color": "red"},
        ],
    )
    rows = client.query(collection_name=NAME, filter='color == "red"', output_fields=["id", "color"])
    print(rows)
    ids = {r["id"] for r in rows}
    assert ids == {1, 3}
    print("PASS")


if __name__ == "__main__":
    main()

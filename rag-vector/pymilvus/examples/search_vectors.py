"""向量 search 取 top-k。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client

NAME = "gallery_search"


def main() -> None:
    client = make_client()
    if client.has_collection(NAME):
        client.drop_collection(NAME)
    client.create_collection(collection_name=NAME, dimension=4, metric_type="COSINE")
    client.insert(
        collection_name=NAME,
        data=[
            {"id": 1, "vector": [1.0, 0.0, 0.0, 0.0], "tag": "x"},
            {"id": 2, "vector": [0.0, 1.0, 0.0, 0.0], "tag": "y"},
            {"id": 3, "vector": [0.95, 0.05, 0.0, 0.0], "tag": "near"},
        ],
    )
    hits = client.search(collection_name=NAME, data=[[1.0, 0.0, 0.0, 0.0]], limit=2, output_fields=["tag"])
    print(hits)
    assert len(hits[0]) == 2
    print("PASS")


if __name__ == "__main__":
    main()

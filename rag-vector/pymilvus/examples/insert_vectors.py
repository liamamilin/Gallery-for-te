"""向集合 insert 若干向量行。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client

NAME = "gallery_insert"


def main() -> None:
    client = make_client()
    if client.has_collection(NAME):
        client.drop_collection(NAME)
    client.create_collection(collection_name=NAME, dimension=4, metric_type="L2")
    data = [
        {"id": 1, "vector": [0.1, 0.2, 0.3, 0.4], "color": "red"},
        {"id": 2, "vector": [0.9, 0.1, 0.0, 0.0], "color": "blue"},
    ]
    res = client.insert(collection_name=NAME, data=data)
    print("insert=", res)
    print("PASS")


if __name__ == "__main__":
    main()

"""创建带 id/vector/color 字段的集合。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client

NAME = "gallery_demo"


def main() -> None:
    client = make_client()
    if client.has_collection(NAME):
        client.drop_collection(NAME)
    client.create_collection(collection_name=NAME, dimension=4, metric_type="COSINE")
    assert client.has_collection(NAME)
    print("created", NAME)
    print("PASS")


if __name__ == "__main__":
    main()

"""drop_collection 删除集合。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client

NAME = "gallery_drop"


def main() -> None:
    client = make_client()
    if client.has_collection(NAME):
        client.drop_collection(NAME)
    client.create_collection(collection_name=NAME, dimension=2)
    client.drop_collection(NAME)
    assert not client.has_collection(NAME)
    print("dropped", NAME)
    print("PASS")


if __name__ == "__main__":
    main()

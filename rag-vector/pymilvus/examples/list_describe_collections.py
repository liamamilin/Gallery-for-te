"""列出集合并 describe_collection。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client

NAME = "gallery_desc"


def main() -> None:
    client = make_client()
    if client.has_collection(NAME):
        client.drop_collection(NAME)
    client.create_collection(collection_name=NAME, dimension=8, metric_type="COSINE")
    names = client.list_collections()
    info = client.describe_collection(NAME)
    print("names=", names)
    print("desc_keys=", list(info.keys()) if isinstance(info, dict) else type(info))
    assert NAME in names
    print("PASS")


if __name__ == "__main__":
    main()

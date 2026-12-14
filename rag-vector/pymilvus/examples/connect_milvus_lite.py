"""用本地文件 URI 连接 Milvus Lite。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _client import make_client, DB


def main() -> None:
    try:
        client = make_client()
    except Exception as e:
        print(f"EXTERNAL_REQUIRED: Milvus Lite unavailable: {e}")
        print("See README for docker milvus / server URI.")
        raise SystemExit(2)
    print(f"uri={DB} client={type(client).__name__}")
    # list collections should work
    cols = client.list_collections()
    print("collections=", cols)
    print("PASS")


if __name__ == "__main__":
    main()

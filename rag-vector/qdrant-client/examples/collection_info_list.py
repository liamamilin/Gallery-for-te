"""创建集合后列出全部集合名并读取 vectors 配置。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    client.create_collection("a", vectors_config=m.VectorParams(size=3, distance=m.Distance.EUCLID))
    client.create_collection("b", vectors_config=m.VectorParams(size=3, distance=m.Distance.DOT))
    names = [c.name for c in client.get_collections().collections]
    print("collections=", sorted(names))
    assert set(names) >= {"a", "b"}
    info = client.get_collection("a")
    print("a.distance=", info.config.params.vectors.distance)
    print("PASS")


if __name__ == "__main__":
    main()

"""使用 QdrantClient(':memory:') 创建本地内存客户端并建集合。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    name = "demo_memory"
    client.create_collection(
        collection_name=name,
        vectors_config=m.VectorParams(size=4, distance=m.Distance.COSINE),
    )
    info = client.get_collection(name)
    print(f"collection={name} points={info.points_count} status={info.status}")
    assert info.points_count == 0
    print("PASS")


if __name__ == "__main__":
    main()

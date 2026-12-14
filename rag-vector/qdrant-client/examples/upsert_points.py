"""向集合 upsert 带 payload 的向量点。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    client.create_collection("docs", vectors_config=m.VectorParams(size=4, distance=m.Distance.COSINE))
    client.upsert(
        collection_name="docs",
        points=[
            m.PointStruct(id=1, vector=[0.1, 0.2, 0.3, 0.4], payload={"lang": "zh", "title": "一"}),
            m.PointStruct(id=2, vector=[0.9, 0.1, 0.0, 0.0], payload={"lang": "en", "title": "two"}),
        ],
    )
    count = client.count("docs", exact=True).count
    print(f"count={count}")
    assert count == 2
    print("PASS")


if __name__ == "__main__":
    main()

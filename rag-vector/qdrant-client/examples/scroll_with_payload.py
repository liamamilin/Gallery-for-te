"""用 scroll 按页取出点及其 payload（不依赖查询向量）。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    client.create_collection("docs", vectors_config=m.VectorParams(size=2, distance=m.Distance.COSINE))
    client.upsert(
        "docs",
        points=[m.PointStruct(id=i, vector=[0.1 * i, 0.2], payload={"i": i}) for i in range(1, 6)],
    )
    records, next_offset = client.scroll("docs", limit=2, with_payload=True, with_vectors=False)
    print(f"page1={[r.id for r in records]} next={next_offset}")
    assert len(records) == 2
    records2, _ = client.scroll("docs", limit=10, with_payload=True)
    assert len(records2) == 5
    print("PASS")


if __name__ == "__main__":
    main()

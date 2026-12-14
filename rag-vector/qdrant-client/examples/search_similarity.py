"""对查询向量做 top-k 相似度搜索（query_points）。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    client.create_collection("docs", vectors_config=m.VectorParams(size=4, distance=m.Distance.COSINE))
    client.upsert(
        "docs",
        points=[
            m.PointStruct(id=1, vector=[1.0, 0.0, 0.0, 0.0], payload={"tag": "x"}),
            m.PointStruct(id=2, vector=[0.0, 1.0, 0.0, 0.0], payload={"tag": "y"}),
            m.PointStruct(id=3, vector=[0.9, 0.1, 0.0, 0.0], payload={"tag": "near-x"}),
        ],
    )
    # qdrant-client 1.20+：search 已移除，改用 query_points
    res = client.query_points(collection_name="docs", query=[1.0, 0.0, 0.0, 0.0], limit=2)
    hits = res.points
    print([(h.id, round(h.score, 4), h.payload) for h in hits])
    assert hits[0].id in (1, 3)
    assert len(hits) == 2
    print("PASS")


if __name__ == "__main__":
    main()

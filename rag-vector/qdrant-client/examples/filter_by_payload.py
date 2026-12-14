"""搜索时用 Filter 限定 payload 字段。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    client.create_collection("docs", vectors_config=m.VectorParams(size=2, distance=m.Distance.COSINE))
    client.upsert(
        "docs",
        points=[
            m.PointStruct(id=1, vector=[1.0, 0.0], payload={"lang": "zh"}),
            m.PointStruct(id=2, vector=[0.99, 0.01], payload={"lang": "en"}),
            m.PointStruct(id=3, vector=[0.98, 0.02], payload={"lang": "zh"}),
        ],
    )
    res = client.query_points(
        collection_name="docs",
        query=[1.0, 0.0],
        query_filter=m.Filter(must=[m.FieldCondition(key="lang", match=m.MatchValue(value="zh"))]),
        limit=5,
    )
    ids = [h.id for h in res.points]
    print("zh_hits=", ids)
    assert set(ids) == {1, 3}
    print("PASS")


if __name__ == "__main__":
    main()

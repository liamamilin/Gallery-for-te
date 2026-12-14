"""set_payload 更新已有点的 payload 字段。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    client.create_collection("docs", vectors_config=m.VectorParams(size=2, distance=m.Distance.COSINE))
    client.upsert("docs", points=[m.PointStruct(id=1, vector=[0.1, 0.2], payload={"status": "draft"})])
    client.set_payload(collection_name="docs", payload={"status": "published", "rev": 2}, points=[1])
    pts = client.retrieve("docs", ids=[1], with_payload=True)
    print("payload=", pts[0].payload)
    assert pts[0].payload["status"] == "published"
    assert pts[0].payload["rev"] == 2
    print("PASS")


if __name__ == "__main__":
    main()

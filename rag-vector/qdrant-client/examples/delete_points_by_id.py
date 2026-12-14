"""按点 id 删除向量。"""
from qdrant_client import QdrantClient
from qdrant_client.http import models as m


def main() -> None:
    client = QdrantClient(":memory:")
    client.create_collection("docs", vectors_config=m.VectorParams(size=2, distance=m.Distance.COSINE))
    client.upsert("docs", points=[m.PointStruct(id=i, vector=[float(i), 0.1], payload={}) for i in (1, 2, 3)])
    client.delete(collection_name="docs", points_selector=m.PointIdsList(points=[2]))
    count = client.count("docs", exact=True).count
    print(f"count_after_delete={count}")
    assert count == 2
    print("PASS")


if __name__ == "__main__":
    main()

import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromadb
from _hash_embed import HashEmbeddingFunction

PATH = Path("/tmp/chroma_gallery_add")

def main() -> None:
    if PATH.exists():
        shutil.rmtree(PATH, ignore_errors=True)
    client = chromadb.PersistentClient(path=str(PATH))
    ef = HashEmbeddingFunction()
    col = client.create_collection("docs", embedding_function=ef)
    col.add(ids=["d1", "d2"], documents=["猫坐在垫子上", "量子计算导论"], metadatas=[{"topic": "pet"}, {"topic": "science"}])
    print(f"count={col.count()}")
    assert col.count() == 2
    print("PASS")

if __name__ == "__main__":
    main()

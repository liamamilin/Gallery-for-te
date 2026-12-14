import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromadb
from _hash_embed import HashEmbeddingFunction

PATH = Path("/tmp/chroma_gallery_update")

def main() -> None:
    if PATH.exists():
        shutil.rmtree(PATH, ignore_errors=True)
    client = chromadb.PersistentClient(path=str(PATH))
    ef = HashEmbeddingFunction()
    col = client.create_collection("docs", embedding_function=ef)
    col.add(ids=["u1"], documents=["old"], metadatas=[{"v": 1}])
    col.update(ids=["u1"], documents=["new"], metadatas=[{"v": 2}])
    got = col.get(ids=["u1"])
    print(got["documents"], got["metadatas"])
    assert got["documents"][0] == "new" and got["metadatas"][0]["v"] == 2
    print("PASS")

if __name__ == "__main__":
    main()

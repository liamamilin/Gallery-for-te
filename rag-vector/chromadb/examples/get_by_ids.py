import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromadb
from _hash_embed import HashEmbeddingFunction

PATH = Path("/tmp/chroma_gallery_get")

def main() -> None:
    if PATH.exists():
        shutil.rmtree(PATH, ignore_errors=True)
    client = chromadb.PersistentClient(path=str(PATH))
    ef = HashEmbeddingFunction()
    col = client.create_collection("docs", embedding_function=ef)
    col.add(ids=["x"], documents=["hello"], metadatas=[{"k": 1}])
    got = col.get(ids=["x"])
    print(got)
    assert got["documents"][0] == "hello"
    assert got["metadatas"][0]["k"] == 1
    print("PASS")

if __name__ == "__main__":
    main()

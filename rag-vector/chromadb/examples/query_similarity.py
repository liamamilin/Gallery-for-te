import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromadb
from _hash_embed import HashEmbeddingFunction

PATH = Path("/tmp/chroma_gallery_query")

def main() -> None:
    if PATH.exists():
        shutil.rmtree(PATH, ignore_errors=True)
    client = chromadb.PersistentClient(path=str(PATH))
    ef = HashEmbeddingFunction()
    col = client.create_collection("docs", embedding_function=ef)
    col.add(ids=["a", "b", "c"], documents=["red apple fruit", "blue ocean water", "green apple fruit"])
    res = col.query(query_texts=["apple"], n_results=2)
    print(res["ids"], res["documents"])
    assert len(res["ids"][0]) == 2
    assert "apple" in " ".join(res["documents"][0])
    print("PASS")

if __name__ == "__main__":
    main()

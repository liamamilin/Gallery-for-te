import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromadb
from _hash_embed import HashEmbeddingFunction

PATH = Path("/tmp/chroma_gallery_where")

def main() -> None:
    if PATH.exists():
        shutil.rmtree(PATH, ignore_errors=True)
    client = chromadb.PersistentClient(path=str(PATH))
    ef = HashEmbeddingFunction()
    col = client.create_collection("docs", embedding_function=ef)
    col.add(ids=["1", "2", "3"], documents=["alpha", "beta", "gamma"], metadatas=[{"lang": "zh"}, {"lang": "en"}, {"lang": "zh"}])
    res = col.query(query_texts=["alpha"], n_results=3, where={"lang": "zh"})
    ids = res["ids"][0]
    print("zh_ids=", ids)
    assert set(ids) <= {"1", "3"} and len(ids) >= 1
    print("PASS")

if __name__ == "__main__":
    main()

import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromadb
from _hash_embed import HashEmbeddingFunction

PATH = Path("/tmp/chroma_gallery_del")

def main() -> None:
    if PATH.exists():
        shutil.rmtree(PATH, ignore_errors=True)
    client = chromadb.PersistentClient(path=str(PATH))
    ef = HashEmbeddingFunction()
    client.create_collection("temp", embedding_function=ef)
    client.delete_collection("temp")
    names = [c.name for c in client.list_collections()]
    print("names=", names)
    assert "temp" not in names
    print("PASS")

if __name__ == "__main__":
    main()

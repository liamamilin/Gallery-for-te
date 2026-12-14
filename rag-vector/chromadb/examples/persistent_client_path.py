import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromadb
from _hash_embed import HashEmbeddingFunction

PATH = Path("/tmp/chroma_gallery_boot")

def main() -> None:
    if PATH.exists():
        shutil.rmtree(PATH, ignore_errors=True)
    PATH.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(PATH))
    col = client.get_or_create_collection("boot", embedding_function=HashEmbeddingFunction())
    print(f"path={PATH} collection={col.name} count={col.count()}")
    assert col.name == "boot"
    print("PASS")

if __name__ == "__main__":
    main()

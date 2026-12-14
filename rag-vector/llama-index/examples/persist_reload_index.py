"""索引 persist 到磁盘再 reload。"""
import sys, shutil
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from llama_index.core import Document, VectorStoreIndex, StorageContext, load_index_from_storage
from _mock_setup import apply_mocks

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "fixtures" / "storage"


def main() -> None:
    apply_mocks()
    if STORE.exists():
        shutil.rmtree(STORE)
    docs = [Document(text="持久化测试文档 A"), Document(text="持久化测试文档 B")]
    index = VectorStoreIndex.from_documents(docs)
    index.storage_context.persist(persist_dir=str(STORE))
    assert STORE.exists()
    storage = StorageContext.from_defaults(persist_dir=str(STORE))
    index2 = load_index_from_storage(storage)
    nodes = index2.as_retriever(similarity_top_k=1).retrieve("测试")
    print(f"reloaded_nodes={len(nodes)}")
    assert len(nodes) == 1
    print("PASS")


if __name__ == "__main__":
    main()

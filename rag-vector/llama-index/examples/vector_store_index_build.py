"""用 MockEmbedding 构建 VectorStoreIndex。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from llama_index.core import Document, VectorStoreIndex
from _mock_setup import apply_mocks


def main() -> None:
    apply_mocks()
    docs = [Document(text=t) for t in ["苹果好吃", "香蕉也甜", "数据库索引"]]
    index = VectorStoreIndex.from_documents(docs)
    print(type(index).__name__)
    assert index is not None
    print("PASS")


if __name__ == "__main__":
    main()

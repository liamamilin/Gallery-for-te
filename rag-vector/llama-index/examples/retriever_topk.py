"""as_retriever 取 top-k 节点。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from llama_index.core import Document, VectorStoreIndex
from _mock_setup import apply_mocks


def main() -> None:
    apply_mocks()
    docs = [Document(text=f"文档片段 {i} 关于主题 {i}") for i in range(5)]
    index = VectorStoreIndex.from_documents(docs)
    retriever = index.as_retriever(similarity_top_k=3)
    nodes = retriever.retrieve("主题 2")
    print(f"n={len(nodes)}")
    for n in nodes:
        print("-", n.get_content()[:40])
    assert len(nodes) == 3
    print("PASS")


if __name__ == "__main__":
    main()

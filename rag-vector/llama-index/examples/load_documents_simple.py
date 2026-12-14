"""用 Document 构造内存文档列表。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from llama_index.core import Document
from _mock_setup import apply_mocks


def main() -> None:
    apply_mocks()
    docs = [
        Document(text="第一篇：关于猫。", metadata={"id": "c1"}),
        Document(text="第二篇：关于狗。", metadata={"id": "d1"}),
    ]
    print([(d.metadata["id"], d.text[:20]) for d in docs])
    assert len(docs) == 2
    print("PASS")


if __name__ == "__main__":
    main()

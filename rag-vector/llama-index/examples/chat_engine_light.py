"""轻量 as_chat_engine 多轮对话（MockLLM）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from llama_index.core import Document, VectorStoreIndex
from _mock_setup import apply_mocks


def main() -> None:
    apply_mocks()
    docs = [Document(text="产品退货需在 7 天内申请。"), Document(text="运费政策因地区而异。")]
    index = VectorStoreIndex.from_documents(docs)
    chat = index.as_chat_engine(similarity_top_k=2)
    r1 = chat.chat("退货期限是多久？")
    r2 = chat.chat("那运费呢？")
    print("r1=", str(r1)[:120])
    print("r2=", str(r2)[:120])
    assert r1 is not None and r2 is not None
    print("PASS")


if __name__ == "__main__":
    main()

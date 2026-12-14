"""VectorStoreIndex.as_query_engine 执行一次查询（MockLLM）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from llama_index.core import Document, VectorStoreIndex
from _mock_setup import apply_mocks


def main() -> None:
    apply_mocks()
    docs = [Document(text="巴黎是法国的首都。"), Document(text="东京是日本的首都。")]
    index = VectorStoreIndex.from_documents(docs)
    qe = index.as_query_engine(similarity_top_k=1)
    resp = qe.query("法国的首都是哪里？")
    print("response=", str(resp)[:200])
    # MockLLM 返回占位文本；此处只验证管线可跑通
    assert resp is not None
    print("PASS")


if __name__ == "__main__":
    main()

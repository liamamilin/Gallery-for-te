"""SimpleDirectoryReader 加载 fixtures/docs 下的 txt。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from llama_index.core import SimpleDirectoryReader
from _mock_setup import apply_mocks

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "fixtures" / "docs"


def main() -> None:
    apply_mocks()
    reader = SimpleDirectoryReader(str(DOCS))
    docs = reader.load_data()
    print(f"count={len(docs)}")
    texts = " ".join(d.text for d in docs)
    assert len(docs) >= 2
    assert "向量" in texts or "LlamaIndex" in texts
    print("PASS")


if __name__ == "__main__":
    main()

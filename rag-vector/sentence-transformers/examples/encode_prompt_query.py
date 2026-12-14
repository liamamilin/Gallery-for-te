"""对查询与文档分别 encode，演示非对称检索向量用法。"""
from sentence_transformers import SentenceTransformer, util

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main() -> None:
    model = SentenceTransformer(MODEL, device="cpu")
    docs = ["Python list comprehension tutorial", "Java garbage collection basics"]
    doc_emb = model.encode(docs, convert_to_tensor=True, normalize_embeddings=True)
    # 查询侧可加简短指令前缀（部分新模型原生支持 prompt；此处用手工前缀演示用法）
    query = "query: learn python lists"
    q_emb = model.encode(query, convert_to_tensor=True, normalize_embeddings=True)
    hits = util.semantic_search(q_emb, doc_emb, top_k=1)[0]
    print("top=", docs[hits[0]["corpus_id"]], "score=", round(hits[0]["score"], 4))
    assert "Python" in docs[hits[0]["corpus_id"]]
    print("PASS")


if __name__ == "__main__":
    main()

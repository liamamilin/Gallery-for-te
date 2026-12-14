# RAG 与向量检索 · Operation Galleries

共享 venv：`.venv_gallery`（Python 3.10）。

| 包 | 端口 | 案例 | 验证 |
| --- | --- | --- | --- |
| [sentence-transformers](sentence-transformers/) | 4311 | 8 | local 8/8 |
| [qdrant-client](qdrant-client/) | 4312 | 8 | local 8/8（`:memory:`） |
| [chromadb](chromadb/) | 4313 | 8 | local 8/8（PersistentClient + HashEmbedding） |
| [pymilvus](pymilvus/) | 4314 | 8 | local 8/8（Milvus Lite） |
| [llama-index](llama-index/) | 4315 | 8 | local 8/8（MockEmbedding/MockLLM） |
| [pymupdf](pymupdf/) | 4316 | 8 | local 8/8 |
| [python-docx](python-docx/) | 4317 | 8 | local 8/8 |
| [unstructured](unstructured/) | 4318 | 8 | local 7 + partial 1（PDF extras） |

各包目录内见 `README.md` / `reports/VERIFY.md`。启动：`python3 scripts/build_content.py && npm run dev`。

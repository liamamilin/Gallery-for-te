# 独立质量审查：rag-vector

- **审查日期**：2026-12-15
- **根目录**：`Gallery_Taxonomy/rag-vector/`
- **包范围**：chromadb, llama-index, pymilvus, pymupdf, python-docx, qdrant-client, sentence-transformers, unstructured
- **方法**：结构盘点、案例 JSON ↔ examples 对齐、VERIFY / verify_run / logs 交叉核对、基础入口与代码抽查；**未**批量重跑、**未**大规模改代码。

## 总判

主题脚手架完整（每包 8 案、`content/`+`examples/`+`reports/`+`site/`+`scripts/`），多数包验证记录与日志一致、主题 README 对 Mock / Milvus Lite / `:memory:` / PDF partial 有概括说明。  
**未发现「宣称跑通但日志无 PASS」或「缺入口脚本」类致命断裂。**  
有 **2 类应优先修的严重问题**（验证标签诚实度、说明与代码不一致），另有多处中等描述/结构噪音。

---

## 严重问题

### S1. llama-index：`verification.status` 标 `local`，实际为 Mock 管线

- **范围**：全部 8 个案例的 `content/cases/*.json` 均为 `"status": "local"`。
- **事实**：除文案外，代码普遍 `from _mock_setup import apply_mocks` 或直接使用 `MockEmbedding` / `MockLLM`（`query_engine_basic`、`chat_engine_light`、`retriever_topk`、`vector_store_index_build` 等）；`load_documents_simple` / `directory_reader_txt` 甚至不需要向量/LLM 仍调用 `apply_mocks()`。
- **披露情况**：`limits` / `result.summary` / 包 README / `versions.json` notes **有** Mock 说明；主题表也写了「MockEmbedding/MockLLM」。
- **为何仍算严重**：审查项明确要求 **mock/local 如实**；SPEC §8.2 要求区分「本地独立运行」与「模拟环境」。**status 字段本身把模拟标成 local**，下游若只信 status 会误判为真实 embedding/LLM 本地跑通。
- **建议（不改大代码）**：将依赖 Mock 的案例 `verification.status` 改为 `mock`（或等价枚举），note 写明 MockEmbedding/MockLLM；纯 Document / DirectoryReader 案例可去掉无意义的 `apply_mocks()`，status 保留 `local`。

### S2. qdrant-client：`search-similarity` 说明与实现 API 不一致

- **代码**（`examples/search_similarity.py`）：注释与调用均为 `client.query_points`（1.20+ 已移除 `search`）。
- **案例 JSON** `explain`：仍写 `"text": "client.search"`；`goal`/`tags` 已是 `query_points`。
- **影响**：站点 bundle 同步了错误 explain，用户按说明抄 API 会直接踩已删除接口。
- **建议**：把 explain 改为 `query_points`，并 `build_content` 刷新 bundle。

---

## 中等问题（摘要）

| ID | 包 | 问题 |
| --- | --- | --- |
| M1 | chromadb | 标题「相似度检索」实际用 `HashEmbeddingFunction`；limits 已披露，但断言很弱（top-2 中含 “apple” 子串），**不验证语义排序**。status=`local` 对 Chroma 本体可接受，宜在 verification.note 再点明哈希向量。 |
| M2 | chromadb | case `setup.files` 写「fixtures/ 下临时持久化」，代码实际用 `/tmp/chroma_gallery_*`；`fixtures/` 下仍有旧 chroma_* 残留，易误导。 |
| M3 | unstructured | `partition_pdf_file` 缺 extras 时打印 `PARTIAL` 后仍 `PASS`；case status=`partial`、主题 README 诚实，但 `verify_run.json` 计为 8/8 passed，易被扫成「全绿」。 |
| M4 | unstructured / sentence-transformers / qdrant / pymupdf 等 | 大量 `explain.text` 仅 API 名或单短句（unstructured 几乎全员如此），**可复用说明偏薄**（无「为何 / 注意点」）。 |
| M5 | 多包 | taxonomy 常有空的 `common` domain（0 案例），结构噪音。 |
| M6 | sentence-transformers | 实跑为真模型 local（日志含 PASS）；存在 HF 未登录警告与 `get_sentence_embedding_dimension` FutureWarning，属小瑕疵。 |

---

## 检查维度结论

| 维度 | 结论 |
| --- | --- |
| **结构** | 8 包布局统一；`meta/taxonomy/refs/versions`、VERIFY、verify_run、logs、site、build/verify 脚本齐全。 |
| **案例独立** | 多数案例自包含；chromadb/llama-index/pymilvus/pymupdf 依赖同目录 `_*.py` helper（README 已声明，可接受）。pymilvus 共享 Lite DB 文件但集合名隔离。未见「必须先跑另一案」的硬依赖（python-docx / pymupdf 可自建 fixture）。 |
| **验证诚实** | unstructured PDF partial、qdrant `:memory:`、milvus lite、ST 真模型 — 总体如实。**例外：S1 llama-index status**；chromadb 哈希向量披露在正文不在 status（M1）。 |
| **description** | 无独立 `description` 字段；靠 `title/goal/result/explain/limits`。meta.description 合格。**薄弱点**：explain 过短（M4）、qdrant explain 错误（S2）。 |
| **基础入口** | 每包均有多个 `level=basic`；可读入口明确（如 open PDF、create docx、memory client、encode basic、connect milvus lite）。unstructured 把 `deps-capability-probe` 也标 basic，价值偏探测而非用户任务。 |
| **代码抽查** | 抽查脚本均可独立理解；qdrant 已跟 1.20 API；llama Mock 注释诚实；unstructured PARTIAL 分支故意 exit 成功。 |

---

## 分包一句话

| 包 | 一句话 |
| --- | --- |
| **chromadb** | 结构与 8/8 local 日志齐，HashEmbedding 规避模型下载且 limits 有说明，但「相似度」案语义弱、路径文案与 `/tmp` 实现不一致。 |
| **llama-index** | 管线案例完整且正文承认 Mock，但 **verification 全标 local 属严重标签不实**，部分纯加载案还多余 apply_mocks。 |
| **pymilvus** | Milvus Lite 本地 8/8 扎实，集合名隔离、helper 清晰，未见严重问题。 |
| **pymupdf** | fixture 自生成、读写抽取覆盖合理，验证诚实；explain 偏短但不误导。 |
| **python-docx** | 案例最自洽（无 helper、可 ensure fixture），basic 入口清楚，质量较好。 |
| **qdrant-client** | `:memory:` 本地验证诚实，但 **search-similarity 的 explain 仍写已删除的 `client.search`（严重）**。 |
| **sentence-transformers** | 真模型 CPU 实跑 8/8，验证可信；explain 偏 API 名、有 HF/弃用警告噪音。 |
| **unstructured** | PDF partial 在 case/VERIFY 层诚实，但 PASS+partial 计入全通过略糊；explain 过薄，deps probe 作为 basic 价值一般。 |

---

## 建议修复优先级（仅建议，本次未改代码）

1. **P0**：llama-index `verification.status` → `mock`（并收紧无 Mock 案例）。  
2. **P0**：qdrant `search-similarity` explain → `query_points`，重建 content bundle。  
3. **P1**：chromadb 路径/文案对齐；unstructured verify 汇总区分 partial；加厚薄弱 explain。

---

## 审查范围外

- 未启动各包 `npm run dev` 做 UI 点击验收。  
- 未在本机重跑 `verify_examples.py`（以现有 `reports/logs` + `verify_run.json` 为准）。  
- 未评估任务空间覆盖是否「够用」（只做既有 8 案质量审查）。

# Sub-Agent B：RAG 与知识库 — 第一轮调研报告

调研日期：2026-12-14  
目标口径：Python `>=3.11`；LangChain / LangGraph **1.x**（PyPI 实测：`langchain==1.4.10`，`langchain-core==1.7.7`，`langchain-text-splitters==1.1.3`）  
对照资产（只读）：`langchain-gallery/`（V1）、`langchain-ops-gallery/`（Ops）

---

## 1. 调研范围

本 Agent 覆盖「把材料变成可检索知识库，再据此回答问题」的完整链路与增强手段：

| 主题 | 调研要点 |
|---|---|
| 文档加载 | `BaseLoader.load` / `lazy_load`；PDF（PyPDF）、Markdown/文本、网页抓取；metadata 保留 |
| 文本切分 | `RecursiveCharacterTextSplitter`、token 切分、`MarkdownHeaderTextSplitter`、结构感知；chunk size/overlap |
| Embedding | `OpenAIEmbeddings` 等；本地可演示的 `FakeEmbeddings` / 确定性向量；`embed_documents` vs `embed_query` |
| 向量数据库 | `InMemoryVectorStore`、Qdrant（内存/持久化）；`add_documents` / `delete` / `similarity_search` / MMR |
| BM25 | `BM25Retriever` + `rank-bm25`；无 Key 关键词召回 |
| 混合检索 | 稠密 + 稀疏；官方推荐手写 RRF 或向量库原生 hybrid |
| Reranking | 两阶段：宽召回 → `CohereRerank` / cross-encoder 精排 |
| 查询改写 | structured output 多查询展开；LangGraph agentic RAG 中的 rewrite 节点 |
| 多路召回 | 多查询 / 多 retriever 并行；`EnsembleRetriever`（现位于 `langchain-classic`） |
| 检索结果融合 | Reciprocal Rank Fusion（权重 + 常数 c）；按稳定 doc id 去重 |
| RAG 问答 | **2-Step**（固定检索再生成）与 **Agentic**（`create_agent` + retrieve tool / LangGraph 自定义图） |
| 引用与来源追踪 | structured `sources` + `sources ⊆ retrieved` 接地校验；chunk metadata（page / header / id） |
| 高级 RAG | 元数据过滤、MMR、ParentDocument / small-to-big、相关性打分重试、Deep Agents 模式（可选进阶） |
| 文档更新与增量索引 | `VectorStore.add_documents` / `delete`；`langchain.indexes.index` + `RecordManager`（`cleanup=incremental|full|scoped_full`） |

**强制基础入口**：从零构建基本 RAG 必须有独立、端到端、可复制运行的案例候选（加载→切分→索引→检索→生成→可观察结果），不能只靠 BM25 拼贴或碎片 API。

---

## 2. 具体任务清单

| 任务 | 希望结果 | 关键组件 | 依赖 | 现有覆盖 | 建议案例 ID |
|---|---|---|---|---|---|
| 从零构建基本向量 RAG | 本地政策/Markdown → 切分 → Embedding → 向量库 → 检索 → 模型作答，终端打印答案 | `RecursiveCharacterTextSplitter`、`InMemoryVectorStore`/`Qdrant`、Embeddings、ChatModel | Embedding+Chat API（或 FakeEmbeddings 仅验证检索段） | **缺口**：V1 `rag-citations` / Ops `markdown-rag-citations` 均为 **BM25**，无「加载→embed→向量检索→生成」完整链 | `basic-vector-rag` |
| 按页加载 PDF 并保留页码 | 打印 `page` metadata 与页首文本 | `PyPDFLoader` | `pypdf`；**local** | V1 `pdf-pages`；Ops `pdf-paged-search` | `pdf-load-pages` |
| 递归切分长文并记录偏移 | 输出块内容 + `start_index` | `RecursiveCharacterTextSplitter(add_start_index=True)` | `langchain-text-splitters`；**local** | V1 `split-long-text` | `split-recursive-offset` |
| 按 Markdown 标题切分 | 每章一块，metadata 含 Header | `MarkdownHeaderTextSplitter` | text-splitters；**local** | V1 `split-markdown`；Ops 内嵌于 `markdown-rag-citations` | `split-md-headers` |
| 按 token 计量切块 | 以 `cl100k_base` 计 token 切分并打印块长 | `from_tiktoken_encoder` | text-splitters + tiktoken；**local** | **缺口** | `split-by-tokens` |
| 用 BM25 查错误码/政策关键词 | 命中含精确码/词的 Document | `BM25Retriever` | `rank-bm25`；**local** | V1 `bm25-lookup`；Ops `local-policy-bm25` | `bm25-keyword-hit` |
| 真实 Embedding 语义检索 + 元数据过滤 | 近义问法命中且地区/类别过滤正确 | `OpenAIEmbeddings`、`InMemoryVectorStore.similarity_search(..., filter=...)` | Embedding API；**external** | V1 `semantic-search` | `embed-semantic-filter` |
| 内存/进程内向量库写入与查询 | 指定 id 写入后 similarity_search 命中 | `QdrantVectorStore` 或 `InMemoryVectorStore`；可 FakeEmbeddings | Qdrant：**local**；真 embedding：**external** | V1 `qdrant-index`；Ops `qdrant-memory-search` | `vectorstore-memory-upsert` |
| BM25+向量混合检索并 RRF 融合 | 同一查询输出融合后的有序 doc id 列表 | BM25 + vector + 手写 RRF（或 classic `EnsembleRetriever`） | 视 embedding；RRF 核心可 **local** | V1 `hybrid-ranking` **仅 RRF 数学**，无真实双路检索端到端 | `hybrid-bm25-vector-rrf` |
| 宽召回后 Rerank 精排 | 打印 rerank 前后顺序对比 | `CohereRerank.compress_documents` 或本地 cross-encoder | Cohere Key 或本地模型；**external** / **partial** | **缺口** | `rerank-two-stage` |
| 查询改写为多子查询再召回 | 打印展开查询 + 去重后的命中 | structured `SearchQueries` + 多路 `similarity_search` | Chat+Embedding API；**external** | **缺口**（agentic 改写见下） | `query-expand-retrieve` |
| 2-Step RAG 带引用校验 | JSON：`answer` + `sources`，且 `sources ⊆ retrieved ids` | retriever + `with_structured_output` + set 差集 | Chat API；**external** | V1 `rag-citations`；Ops `markdown-rag-citations` + `citation-grounding-guard`（BM25 路径） | `rag-answer-citations` |
| Agentic RAG（检索作 tool） | Agent 决定是否检索后作答；无检索问题直接回 | `create_agent` + `@tool retrieve` 或 LangGraph `StateGraph` | Chat+Embedding；**external** | **缺口** | `agentic-rag-retrieve-tool` |
| 增量索引：改一文不重建全库 | 第二次 index 只 upsert 变更源并清理旧 chunk | `index(..., cleanup="incremental", source_id_key=...)` + `RecordManager` | 向量库 + RecordManager 后端；**local**/mock 可演示 | **缺口** | `index-incremental-update` |
| 高级：相关性打分 + 改写重试 | 不相关则 rewrite 再检索，相关才生成 | LangGraph 条件边 + structured grade | Chat+Embedding；**external** | **缺口**（官方 agentic-rag 教程有完整模式） | `rag-grade-rewrite-loop` |
| 高级：MMR 去冗余召回 | 对比 similarity vs MMR 命中多样性 | `max_marginal_relevance_search` | Embedding；**external** 或 Fake；**partial** | **缺口** | `retrieve-mmr-diverse` |

任务行数：16（≥12）。

---

## 3. 分类建议

建议 **domain = `rag`**（与 Ops 一致；相对 V1 的 `retrieval` 更贴「目标成果」命名）。

| group | 含义 | level 示例 |
|---|---|---|
| `ingest` | 加载、切分、metadata、建索引 | basic：`pdf-load-pages`、`split-recursive-offset`；standard：`split-by-tokens`、`index-incremental-update` |
| `retrieve` | BM25、向量、混合、RRF、MMR、rerank、查询改写 | basic：`bm25-keyword-hit`、`vectorstore-memory-upsert`；standard：`hybrid-bm25-vector-rrf`、`query-expand-retrieve`；advanced：`rerank-two-stage`、`retrieve-mmr-diverse` |
| `answer` | 2-Step RAG、引用接地、Agentic RAG | **basic（必收）**：`basic-vector-rag`、`rag-answer-citations`；standard：`agentic-rag-retrieve-tool`；advanced：`rag-grade-rewrite-loop` |

跨域复用（归 Agent F / common，但 RAG 案例会引用）：Streaming、Structured Output、Checkpoint、LangSmith 评估。

**分类微调建议**：V1 将「导入与切分 / 检索与排序 / 知识库问答」分在 `retrieval` 下合理；V2 应用 outcome 名 `rag`，并把「增量索引」明确放进 `ingest`，避免只出现在运维文档。

---

## 4. 重要官方来源

均已实际查阅（WebFetch / WebSearch + PyPI）：

| URL | 用途 |
|---|---|
| https://docs.langchain.com/oss/python/langchain/knowledge-base | 官方「语义搜索引擎」教程：PDF→切分→Embedding→向量库→retriever；含最小 RAG 衔接 |
| https://docs.langchain.com/oss/python/langchain/retrieval-optimization | 检索质量手册：元数据过滤、查询变换、BM25+RRF 混合、MMR、CohereRerank；基线为 `create_agent` + retrieve tool |
| https://docs.langchain.com/oss/python/langchain/chunking | 切分策略：递归/token/结构/small-to-big；明确 `ParentDocumentRetriever` 在 `langchain-classic`；SemanticChunker 在 experimental 且不推荐新建 |
| https://docs.langchain.com/oss/python/langgraph/agentic-rag | 自定义 Agentic RAG：加载网页→tiktoken 切分→InMemoryVectorStore→ToolNode→grade/rewrite/generate |
| https://docs.langchain.com/oss/python/integrations/vectorstores | VectorStore 统一接口：`add_documents` / `delete` / `similarity_search`；InMemory 初始化范式 |
| https://docs.langchain.com/oss/python/integrations/document_loaders/index | Document loader 接口：`load` / `lazy_load` |
| https://reference.langchain.com/python/langchain-core/indexing/api/index | 增量索引 API：`cleanup=incremental|full|scoped_full` + `RecordManager` + `source_id_key` |
| https://docs.langchain.com/oss/python/releases/langchain-v1 | v1 变更：旧 Retrievers（如 `MultiQueryRetriever`、`EnsembleRetriever`）迁入 `langchain-classic` |
| https://docs.langchain.com/oss/python/deepagents/rag | Deep Agents RAG 进阶模式（skills / rubric / offload）；非基础入口，作 advanced 参考 |

注：旧书签 `docs.langchain.com/oss/python/langchain/rag` 现导向 Deep Agents RAG，基础 2-Step 请以 **knowledge-base + retrieval-optimization** 为准。

---

## 5. 典型完整案例候选

每个候选均为「一件具体事情的最小完整实现」，禁止 API 碎片条目。

### 5.1 `basic-vector-rag`（**基础入口，最高优先**）

- **title**：从零对本地政策 Markdown 做向量 RAG 并打印答案  
- **goal / result**：单脚本：读入 fixtures 政策 → 切分 →（OpenAI 或可切换 Fake）Embedding → `InMemoryVectorStore` → `similarity_search` → Chat 基于上下文作答 → 打印答案与命中 chunk id  
- **完整到什么程度**：ingest+retrieve+generate 闭环；含 `setup.install/env/files`；**禁止**只停在检索  
- **verification**：`external`（真模型）；可另附 `partial` 变体用 FakeEmbeddings 只验检索段  
- **level**：basic | **group**：answer

### 5.2 `rag-answer-citations`

- **title**：检索后结构化作答并校验引用 ID  
- **goal**：`answer` + `sources`，非法引用抛错  
- **完整到**：retriever（建议向量路径，BM25 作对照变体）+ structured output + grounding 断言  
- **verification**：`external`；接地差集逻辑可抽 `local` 单测  
- **对照**：升级 V1 `rag-citations` / Ops `markdown-rag-citations`（二者现为 BM25）

### 5.3 `hybrid-bm25-vector-rrf`

- **title**：对同一批 chunk 跑 BM25 与向量检索并用 RRF 融合  
- **goal**：打印两路原始排名与融合后 top-k id  
- **完整到**：真实双路召回 + RRF（可采用官方 retrieval-optimization 手写函数；可选对比 `langchain_classic.retrievers.EnsembleRetriever`）  
- **verification**：向量段 `external` 或 FakeEmbeddings 使主干 `local`/`mock`  
- **对照**：V1 `hybrid-ranking` 仅为纯函数，需升级为端到端

### 5.4 `rerank-two-stage`

- **title**：先取 20 条相似再 Rerank 到 4 条并对比顺序  
- **goal**：打印 before/after 排序  
- **完整到**：索引 → 宽召回 → `CohereRerank`（或文档化本地 cross-encoder 替代）→ 可接入一句生成（可选）  
- **verification**：`external`（Cohere）；本地 cross-encoder 标 `partial`

### 5.5 `query-expand-retrieve`

- **title**：把含糊问题改写成 1–3 条检索查询并合并去重命中  
- **goal**：打印展开 queries 与去重后的 chunk 列表  
- **完整到**：structured output 改写 + 多路 similarity_search + dedupe（对齐官方 retrieval-optimization）  
- **verification**：`external`

### 5.6 `agentic-rag-retrieve-tool`

- **title**：用 `create_agent` 把检索暴露为 tool，由模型决定是否检索  
- **goal**：闲聊不检索；知识问题触发 tool 后 grounded 回答  
- **完整到**：建库 + `@tool(response_format="content_and_artifact")` + `create_agent`；打印 tool 是否被调用  
- **verification**：`external`  
- **related advanced**：`rag-grade-rewrite-loop`（LangGraph 官方教程完整移植）

### 5.7 `index-incremental-update`

- **title**：修改一份源文档后增量索引，旧 chunk 被清理  
- **goal**：两次 `index` 运行后，打印 upsert/skip/delete 计数与检索结果变化  
- **完整到**：`RecordManager` + `cleanup="incremental"` + `source_id_key`；向量库可用 InMemory/Qdrant + FakeEmbeddings 以便 **local**  
- **verification**：`local`（FakeEmbeddings）或 `mock`

### 5.8 `pdf-to-rag-pages`（基础 ingest→answer 变体）

- **title**：加载带页码 PDF，切分索引后回答并回传页码  
- **goal**：答案旁打印 `page` metadata  
- **完整到**：`PyPDFLoader` → split → vector/BM25 → 生成（至少检索打印页码；完整版带生成）  
- **verification**：检索段 `local`；生成 `external`  
- **对照**：合并强化 Ops `pdf-paged-search` + 问答

### 附加（超过 8，供排期）

- `bm25-keyword-hit` / `vectorstore-memory-upsert` / `split-by-tokens` / `retrieve-mmr-diverse` / `rag-grade-rewrite-loop` — 见任务表；粒度保持「可单独复制运行」。

案例候选核心 ≥8，且含 **`basic-vector-rag`**。

---

## 6. 发现的缺口

### 相对现有两仓库

| 缺口 | 说明 |
|---|---|
| **无完整「向量版基本 RAG」** | 现有端到端问答（`rag-citations`、`markdown-rag-citations`）全部走 BM25；`semantic-search` / `qdrant-*` 停在检索，未接生成 |
| 混合检索未端到端 | V1 `hybrid-ranking` 是纯 RRF；没有「同语料双路召回→融合→（可选）回答」 |
| 无 Rerank | 官方将 rerank 标为多数场景最大单项增益，两仓库均无 |
| 无查询改写 / 多路召回案例 | 无 MultiQuery 风格或 structured 多查询展开 |
| 无 Agentic RAG | 无 `create_agent`+retrieve tool，无 LangGraph grade/rewrite 环 |
| 无增量索引 | 无 `RecordManager` / `index(cleanup=...)` |
| 切分覆盖不全 | 有递归与 Markdown；缺 **token 切分**、small-to-big / ParentDocument |
| 加载面偏窄 | 以 PDF+内联 Markdown 为主；缺目录批量加载、网页加载作为独立可运行案例（agentic-rag 教程有网页，仓库未吸收） |

### 相对官方能力（2026-12）

| 官方能力 | Gallery 状态 |
|---|---|
| knowledge-base 语义搜索 + 最小 RAG | 未收齐为「复制即跑」基础案例 |
| retrieval-optimization 技术栈（filter / rewrite / hybrid / MMR / rerank） | 仅 hybrid 数学与 BM25/向量碎片 |
| LangGraph agentic-rag（grade + rewrite） | 未收录 |
| `create_agent` + retrieve tool 作为默认 Agentic 入口 | 未收录 |
| indexing API 增量清理 | 未收录 |
| `langchain-classic` 中的 Ensemble / MultiQuery / ParentDocument | 未收录；若采用需显式依赖 classic 并标注 |
| Deep Agents RAG | 超出本轮基础范围，可标 advanced 远期 |

### 可本地无 Key vs 需真实 API

| 类型 | 案例方向 |
|---|---|
| **local** | PDF 加载、切分、BM25、RRF 纯函数、FakeEmbeddings+Qdrant/InMemory、引用差集校验、增量索引（假向量） |
| **external** | 真 Embedding、Chat 生成、CohereRerank、Agentic / 多查询改写 |
| **partial** | 向量 RAG 拆成「local 检索断言 + external 生成」两段验证 |

---

## 7. 版本及兼容性注意事项

1. **统一 1.x 栈**：`langchain`、`langchain-core`、`langchain-text-splitters`、`langchain-openai` 等同主版本线；禁止混用 0.3.x 与 1.x（论坛与依赖约束均不兼容）。  
2. **PyPI 快照（调研当日）**：`langchain==1.4.10`，`langchain-core==1.7.7`，`langchain-text-splitters==1.1.3`（另有更新线声明需 `langchain-core>=1.4.7,<2`）。  
3. **过时 / 迁移 API**：  
   - `AgentExecutor`、旧 LCEL 拼装 RAG chain → 改用 **2-Step 显式检索+生成** 或 **`create_agent` + tool** / LangGraph。  
   - `MultiQueryRetriever`、`EnsembleRetriever`、`ParentDocumentRetriever`、`ContextualCompressionRetriever` → 默认在 **`langchain-classic`**；新文档偏好手写 RRF / structured 多查询 / 自定义 tool。  
   - 教程中的 `get_relevant_documents` → 统一 `retriever.invoke`。  
4. **VectorStore 非 Runnable**：需 `as_retriever()` 或 `@chain` / `@tool` 包装后再进 Agent。  
5. **过滤语法因库而异**：Pinecone/PGVector 多用 dict filter；`InMemoryVectorStore` 常用谓词函数——案例需按所选库写清。  
6. **BM25 中文**：默认空白分词不适合中文；案例 limits 必须写明（预分词或改走向量/混合）。  
7. **Embedding 模型绑定**：更换 embedding 模型必须重建索引；FakeEmbeddings 仅演示接口，不可当质量基线。  
8. **增量索引**：`cleanup="full"` 要求 loader 返回全集，否则误删；跨 batch 同 `source_id` 在 incremental 下可能有冗余工作——案例应用小 fixture 演示。  
9. **文档 URL 漂移**：`/langchain/rag` 现为 Deep Agents；基础教程以 knowledge-base / retrieval-optimization / langgraph/agentic-rag 为准，写 refs 时避免误链。

---

## 附录：现有仓库 RAG 相关案例速查

**V1 `langchain-gallery`（domain=retrieval）**  
`pdf-pages` · `split-markdown` · `split-long-text` · `bm25-lookup` · `semantic-search` · `qdrant-index` · `hybrid-ranking` · `rag-citations`；（评估）`retrieval-recall`

**Ops `langchain-ops-gallery`（domain=rag）**  
`local-policy-bm25` · `markdown-rag-citations` · `pdf-paged-search` · `qdrant-memory-search` · `citation-grounding-guard`

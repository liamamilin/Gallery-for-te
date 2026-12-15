# Gallery Taxonomy 全库审查总报 · Round 1

审查方式：8 路独立子 Agent 按主题并行；对照 Operation Gallery 标准（结构、完整性、验证诚实、语言、基础入口、代码抽查）。  
分主题详报见同目录 `review-*.md`。

## 总评

| 维度 | 结论 |
| --- | --- |
| 覆盖面 | 59 包均有 Gallery 骨架与 ≥8 案例，总索引可用 |
| 验证诚实 | 多数包不伪造 local；少数 **status 标签**与实现不符（见 P0） |
| 站点体验 | 共享 Pages Viewer 已修标题/用途；**各包独立 site** 仍有模板残留与徽章映射问题 |
| 内容深度 | A 级多数可用；bitsandbytes / langfuse / 部分 mock API 包偏弱 |

**本轮结论：有条件通过。** 先修跨包共性问题与 P0，再补弱包内容。

## P0（应尽快修）

1. **验证徽章映射错误**（多主题）：`mock` / `partial` 在 UI 被显示成「未验证」，与 VERIFY 矛盾。  
2. **llama-index**：案例为 MockEmbedding/MockLLM，但 `verification.status` 标 `local`。  
3. **langchain 迁入**：`package.json` 仍指向不存在的 `.venv312`，`npm run build:content` 失败。  
4. **trl**：同一案例 VERIFY 详节与 case JSON 状态冲突（local vs external）。  
5. **langfuse**：默认几乎不触达真实 SDK（自研 Mock 掏空能力）。

## P1（高优先）

1. 多包 `index.html` 仍残留 LangChain Gallery V2 标题/描述。  
2. 顶栏写死「通用操作」；部分包无 common 域或空组，点击 404/空。  
3. `intermediate` level 徽章未中文化。  
4. qdrant `search-similarity` explain 仍写已删除的 `client.search`。  
5. openai `structured-json-schema` 名实为 `json_object`。  
6. stdlib 约 109 案 `result.sample` 字面 `\n`，预览挤成一行。  
7. bitsandbytes：local 案不调用目标包；核心路径多为 SKIP。  
8. taxonomy 空组（sse disconnect、vllm server/client、otel traces/basic、langfuse client 等）。

## 主题摘要

| 主题 | 报告 | 一句话 |
| --- | --- | --- |
| model-loading-training | [review-model-loading-training.md](review-model-loading-training.md) | 多数扎实；trl 冲突、bitsandbytes 保真度差 |
| model-api | [review-model-api.md](review-model-api.md) | ollama/litellm 较好；徽章与模板残留；云 SDK 多 mock |
| data-validation | [review-data-validation.md](review-data-validation.md) | 案例强；partial 徽章与空 common 是主伤 |
| rag-vector | [review-rag-vector.md](review-rag-vector.md) | pymilvus/pymupdf/docx 好；llama-index 标签不实 |
| agent-workflows | [review-agent-workflows.md](review-agent-workflows.md) | mcp/smolagents/crewai 好；langchain 工程入口未收尾 |
| api-serving | [review-api-serving.md](review-api-serving.md) | fastapi/httpx/uvicorn 强；vllm 诚实但叙事紧 |
| eval-observability | [review-eval-observability.md](review-eval-observability.md) | pytest 标杆；langfuse 最弱 |
| stdlib | [review-stdlib.md](review-stdlib.md) | 验证可信；sample `\n` 与 LLM 锚点偏弱 |

## 建议修复顺序

1. 共享 UI：徽章映射、通用操作显隐、level 徽章、index.html 品牌残留（批处理）。  
2. 标签诚实：llama-index → mock/partial；trl 对齐；pytest note 回写。  
3. langchain `package.json` 改用 `python3`。  
4. 文案/API 名实：qdrant explain、openai schema 命名。  
5. 弱包补强（下一轮）：bitsandbytes、langfuse、stdlib sample 换行。


## Round 1 已落地的修复

- 共享/各包 `main.js`：`mock`/`partial` 徽章文案；`intermediate` 级别；无 common 时隐藏「通用操作」导航（约 61 文件）。
- 54 个 `site/index.html` 去掉 LangChain Gallery V2 残留标题。
- `langchain/package.json`：`build:content` 改为 `python3`。
- `llama-index` 8 案 verification：`local` → `mock`，并重建 bundle。
- `qdrant-client` search 案例 explain 改为 `query_points`。
- `trl` VERIFY 详节与 case 对齐为 `external`。
- `stdlib` 109 案 `result.sample` 字面 `\n` 改为真实换行，并重建 bundle。
- `openai`：`structured-json-schema` 更名为 `structured-json-object`（名实对齐 json_object）。
- `pytest`：回写 verification.note / evidence，去掉「待实跑后更新」。
- 全库修剪 **42** 个无案例的 taxonomy 空组。
- `bitsandbytes` / `langfuse`：meta.description 明确无 GPU / 无密钥时的验证边界。
- 全库 59 包 `build_content.py` 重建通过。

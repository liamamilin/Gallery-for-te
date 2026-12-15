# 独立质量审查：agent-workflows

- **审查日**：2026-12-15
- **角色**：独立质量审查 Agent（不沿用各包建设自评）
- **根目录**：`Gallery_Taxonomy/agent-workflows/`
- **范围**：crewai · dspy · langchain · langgraph · mcp · pydantic-ai · smolagents
- **方法**：结构清单核对、taxonomy/case/example/bundle 交叉校验、verification 证据链审计、基础入口覆盖、langchain 与 `langchain-gallery-v2` 迁入对比、代码抽查（未大规模复跑 LLM）
- **本轮原则**：只出报告，不大规模改代码

---

## 总判

| 项 | 结论 |
|---|---|
| 总体 | **有条件通过**（案例本体与 bundle 同源质量整体可用；存在 2 项严重问题需先修） |
| 案例合计 | 89（10+9+33+10+9+10+8） |
| **严重 (P0)** | **2** |
| **重要 (P1)** | **4** |
| **次要 (P2)** | **若干**（见下） |

七包均具备：`content/`（taxonomy/cases/meta/refs/versions/CASE_SPEC/LOCAL_MODEL）、`examples/`、`site/public/content/bundle.json`、`reports/DELIVERY.md`。  
除 langgraph 外均有 `content/verification.json`；除 langchain 外均有顶层 `research/VERIFY.md`（langchain 为分目录 `research/build-*/VERIFY.md`，可接受）。

---

## 严重问题（P0）

### 1. langchain 迁入后 `npm run build:content` / `npm run dev` 硬依赖缺失的 `.venv312`

| | |
|---|---|
| **位置** | `agent-workflows/langchain/package.json` → `".venv312/bin/python scripts/build_content.py"` |
| **证据** | 迁入目录内 **无** `.venv312` / `.venv`；执行 `npm run build:content` 得到 `sh: .venv312/bin/python: No such file or directory`。同脚本用系统 `python3` 可正常写出 33 案 bundle。兄弟仓库 `langchain-gallery-v2/.venv312` 仍在，但总库路径未带上 venv。 |
| **影响** | README 写「`npm run dev`」即可启动网站，按文档操作会失败；迁入「可独立运行」不成立。 |
| **建议** | 与其他包对齐为 `python3 scripts/build_content.py`（构建脚本仅需标准库），或在 README/`package.json` 明确要求先建 `.venv312` 且脚本做存在性检查。 |

### 2. langchain `verification.evidence` 大面积不可用（样本输出冒充证据路径）

| | |
|---|---|
| **位置** | `content/cases/*.json` 与 `content/verification.json` 同步 |
| **证据** | 33 案中：`evidence` 以 `research/...` 开头 **18**；**空** **7**（多为无模型工作流）；**把 stdout/JSON 样本写进 evidence** **8**（如 `basic-pydantic-extract`、`classify-ticket-literal`、`sqlite-fixed-query`、`describe-image-standard` 等）。对应 VERIFY 实际在 `research/build-c|e/VERIFY.md`，但机器可读字段未指向文件。 |
| **影响** | 验证汇总无法做证据链校验；与 CASE_SPEC「evidence 指向实跑记录」口径冲突。status/note 本身大体诚实，**不是把未跑标成 local 的造假**，但是元数据严重损坏。 |
| **建议** | 将 8 案 evidence 改为真实 `research/build-*/VERIFY.md#id`；7 案无模型案可指向对应 VERIFY 段落或统一写 `research/build-d/VERIFY.md` 等，避免空字符串。 |

---

## 重要问题（P1）

### 1. langgraph 缺少 `content/verification.json`，案例均无 `evidence`

- 有完整 `research/VERIFY.md` + `research/logs/`，案例 status（含 `tool-node-weather=mock`）标注诚实。
- 但主题内其余 6 包与统一布局均有汇总 JSON；langgraph 10 案 `verification.evidence` 全为缺失。
- **建议**：从 VERIFY.md 生成 `verification.json`，并为每案补 evidence 锚点。

### 2. langchain 若干案例使用共享 helper 但未在 `setup.files` 声明

抽查未声明：

| 案例 | 实际 import | setup.files |
|---|---|---|
| `basic-pydantic-extract` / `classify-ticket-literal` / `summarize-fixed-bullets` | `_gallery_runtime` | `[]` |
| `nl-filter-sql` / `describe-image-standard` | `_gallery_runtime` | 仅有 fixtures |
| `bm25-keyword-hit` | `_bm25_local` | 仅有 fixtures |
| `hybrid-bm25-vector-rrf` | `_bm25_local`（已声明 `_gallery_runtime`） | 缺 `_bm25_local` |

CASE_SPEC 允许共享 helper，但要求在 `setup.files` 声明。不影响 `sys.path` 实跑，损害「自包含说明」诚实度。

### 3. taxonomy 预留空 group 仍多（覆盖幻觉风险已部分缓解）

| 包 | 空 group 数 | 示例 |
|---|---|---|
| langchain | **13** | `agents/collab`、`agents/longrun`、`rag/ops`、`multimodal/audio`… |
| langgraph | 5 | `graphs/state`、`persistence/resume`、`hitl/interrupt`… |
| smolagents | 3 | `tools/custom`、`models/litellm`、`common/runtime` |
| mcp | 2 | `transport/lifecycle`、`tools/define` |

站点首页/域页已对 `groups` 按「有案例才展示」过滤（ROUND3 P1 已修），**用户侧覆盖假象基本消除**；taxonomy 仍像未建路线图，易误导后续建设统计。建议删空组或显式 `"status":"planned"`。

### 4. langchain 迁入文档仍指向旧绝对路径

- `reports/DELIVERY.md` 写源码在 `.../langchain-gallery-v2`。
- 总库 README 已声明以 `Gallery_Taxonomy` 为准；包内交付文档未改口，增加「到底以哪份为准」成本。

---

## 检查维度摘要

### 结构

七包骨架齐全；端口在 `package.json` 中错开（langgraph 4321 … crewai 4325/dspy 4326；langchain 保留 4174）。  
**唯一结构性硬伤**：langgraph 无 `verification.json`；langchain 构建脚本绑死 venv（见 P0）。

### 案例独立

- **未发现**案例互相 `import` 其他案例模块。
- 允许的共享：`_gallery_llm` / `_gallery_runtime` / `_bm25_local`；mcp 用 `examples/_servers/`（路径相对本文件，合理）。
- crewai / dspy / pydantic-ai / smolagents 多在 `setup.files` 声明 helper；langchain 声明不完整（P1）。
- 多数包用 `sys.path.insert` 加载同目录 helper——可运行，风格偏脚手架，非阻断。

### 验证诚实

| 包 | 结论 |
|---|---|
| crewai | `memory-crew=partial`（缺 chromadb 降级）标注正确；其余 local + evidence 路径存在 |
| dspy | 9/9 local；evidence → `research/VERIFY.md` |
| langchain | status 未见明显造假；**evidence 字段损坏（P0）**；无模型工作流 note 诚实 |
| langgraph | `tool-node-weather=mock` 诚实；缺汇总 JSON / evidence（P1） |
| mcp | 9/9 local；明确无 LLM；evidence OK |
| pydantic-ai | 10/10 local；VERIFY 与 note 对齐 |
| smolagents | 8/8 local；`research/runs/*.txt` 证据齐全 |

未把 Mock/降级普遍标成 local（抽查未见）；langchain evidence 问题是「字段写错」而非「状态撒谎」。

### description / 文案

- CASE_SPEC **不要求**案例级 `description` 字段；站点用 `goal`（兼 fallback `description`）。七包案例均有非空 `title`/`goal`/`explain`。
- domain 级 `description` 均非空；group 多为 `[id, label]` 二元组（无独立 description，与站点实现一致）。
- 文案质量整体可用：标题动词结果明确；假检索/Mock（如 dspy `retrieve-then-answer`、langgraph ToolNode）在 title/limits/tags 中可见。

### 基础入口

| 包 | 判断 |
|---|---|
| langchain | 七大强制入口均在：`first-create-agent`、`weather-tool-agent`、`agent-multi-turn-memory`、`basic-vector-rag`、`basic-linear-workflow`、`basic-pydantic-extract`、`sqlite-fixed-query` |
| langgraph | 线性图 / 条件路由 / 并行 / checkpoint / interrupt / ToolNode / stream 等主干齐全 |
| mcp | define tool / stdio / client list&call / resource / prompt / error / session 覆盖完整 |
| pydantic-ai | first agent / tool / structured / deps / stream / model compat / TestModel 冒烟齐全 |
| smolagents | CodeAgent + ToolCallingAgent + @tool + Ollama + managed + 安全边界齐全 |
| crewai | sequential crew / agent 塑造 / tool / LLM 接入 / kickoff 输出 / context / flow 齐全；hierarchical/memory 为进阶 |
| dspy | Predict / Signature / CoT / ReAct / Bootstrap / 配置 LM 齐全 |

### langchain 迁入质量

| 检查 | 结果 |
|---|---|
| cases 数量 vs 源库 | 33 = 33，文件名集合一致 |
| examples 字节对比 | **33/33 与 `langchain-gallery-v2` 完全一致** |
| bundle 内 code vs examples | **33/33 一致** |
| Agent API | 抽查均为 `langchain.agents.create_agent`；未见 AgentExecutor / 旧 create_react_agent |
| 并行图 | `graph-parallel-join` 明确禁止 RunnableParallel 冒充 |
| 可启动性 | **失败**：`package.json` 依赖未迁入的 `.venv312`（P0） |
| 文档 | DELIVERY 仍指旧路径（P1） |

结论：**内容迁入完整，工程入口未收尾。**

### 代码抽查（抽样）

| 样本 | 观察 |
|---|---|
| `crewai/examples/first_sequential_crew.py` | 双 Agent + sequential kickoff，顶层可执行；依赖 `_gallery_llm`（已声明） |
| `dspy/examples/first_predict_qa.py` | Signature+Predict 最小闭环 |
| `mcp/examples/client_call_tool.py` | stdio Client + 同目录 `_servers`，有 `__main__` |
| `langgraph/.../tool_node_weather` 元数据 | mock + limits 诚实 |
| `pydantic-ai/.../structured_ticket_extract.py` | `use_test_model()` 分支内 `pass` 仅为注释性占位，随后仍 `run_sync`，非残缺实现 |
| `smolagents` runs 日志 | 与 verification note 数字（如 sum=210）可对齐 |
| langchain helpers | `_gallery_runtime` 仅环境默认，不藏业务 Tool |

未发现「伪代码页 / 跨案例复制 Tool / 空实现冒充案例」。

---

## 各包一句话

| 包 | 一句话 |
|---|---|
| **crewai** | 10 案结构完整、bundle 同源，`memory-crew` partial 标注诚实，是主题内较规范的 B 档交付。 |
| **dspy** | 9 案从 Predict 到 Bootstrap 入口清楚，验证与 helper 声明整齐，假检索案例表述诚实。 |
| **langchain** | 33 案内容与源库字节级一致且七大基础入口齐全，但迁入后 npm 构建绑死缺失 venv，且 verification.evidence 大面积损坏。 |
| **langgraph** | 10 案图能力覆盖好、mock 标注诚实、代码均有 `__main__`，缺 verification.json 与 evidence 链。 |
| **mcp** | 9 案无 LLM 可复现、stdio/client/server 闭环干净，仅少量 taxonomy 空组。 |
| **pydantic-ai** | 10 案类型安全 Agent 主路径齐全，VERIFY 与 local 一致，脚本多为顶层执行风格。 |
| **smolagents** | 8 案双范式+安全边界清楚，runs 证据最扎实，taxonomy 有 3 个未填充空组。 |

---

## 建议修复优先级（供主 Agent，本审查不改代码）

1. **立刻**：langchain `package.json` 构建解释器改为可移植的 `python3`（或文档+检测）。
2. **立刻**：回填 langchain 8+7 案的 `evidence` 路径，并同步 `verification.json`。
3. **短期**：补 langgraph `verification.json` + 案例 evidence。
4. **短期**：langchain `setup.files` 补齐 `_gallery_runtime` / `_bm25_local`。
5. **清理**：删或标记 taxonomy 空 group；更新 langchain DELIVERY 路径口径。

---

## 抽查命令备忘

```bash
# 迁入构建失败复现
cd Gallery_Taxonomy/agent-workflows/langchain && npm run build:content

# 同脚本系统 Python 可成功
python3 scripts/build_content.py

# examples 与源库一致性（审查时 33/33 sha256 相同）
# verification.evidence 非 research/ 前缀者计为损坏
```

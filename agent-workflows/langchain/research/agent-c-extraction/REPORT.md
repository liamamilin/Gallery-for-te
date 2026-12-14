# Agent C — 文档处理与信息提取（第一轮调研报告）

调研日：2026-12-14。对照只读资产：`langchain-gallery`（V1）、`langchain-ops-gallery`（Ops）。本目录仅交付本报告。

查阅版本（PyPI urllib）：`langchain==1.6.0`，`langchain-core==1.9.4`，`langgraph==1.3.3`，`langchain-docling==3.0.0`，`langchain-unstructured==1.0.1`，`langchain-pymupdf4llm==2.2.0`，`pydantic==2.14.4`。目标口径：Python `>=3.11`，LangChain / LangGraph **1.x**。

---

## 1. 调研范围

本 Agent 覆盖「按目标成果」域：**文档处理与信息提取**，以及与之直接相关的通用操作（Structured Output / 批处理）。

| 子域 | 具体内容 |
|---|---|
| 文件处理 | PDF、Markdown、Word（DOCX）、CSV 等本地文件 → `Document` |
| 文档解析 | 按页 / 按元素 / 按 Markdown 导出；布局与元数据（页码、标题） |
| 表格提取 | 从 PDF/HTML 表或 CSV 行得到可校验结构（非仅扁平文本） |
| OCR | 扫描件 PDF / 图片文字化（本地 OCR 插件或云端 Document Intelligence）；与视觉模型截图抽字段区分边界 |
| 信息抽取 | 字段级 / 嵌套列表 / 长文分块抽取后合并 |
| 分类 | 封闭标签（`Literal`）工单/意图分类 |
| 摘要 | 短文固定条数摘要；长文 map→merge（勿用过时 `load_summarize_chain` 作为主路径） |
| 清洗与转换 | 加载后规范化、去噪、schema 校验与非法值拦截 |
| Pydantic 结构化提取 | `with_structured_output` / `create_agent(response_format=...)` |
| 批量文档处理 | 目录多文件、`.batch()` 并发抽取、失败隔离 |

**强制基础入口**：基本结构化提取必须有**完整独立**案例候选（见 §5 `basic-pydantic-extract`）。

**边界（交给其他 Agent）**：向量检索与引用问答主路径 → Agent B；多模态纯图像理解（非文档 OCR 主路径）→ Agent E；工作流编排壳 → Agent D；观测评估 → Agent F。本域可引用但不重复建设 RAG 全链路。

---

## 2. 具体任务清单

| 任务 | 希望结果 | 关键组件 | 依赖 | 现有覆盖 | 建议案例 ID |
|---|---|---|---|---|---|
| 从短文本抽出联系人字段并校验 | 终端打印经 Pydantic 校验的 JSON（可空字段为 null） | `ChatModel.with_structured_output` + Pydantic | API Key | V1 `extract-contact`；Ops `extract-contact-email` | `basic-pydantic-extract` |
| 从备注抽出嵌套订单行 | `order_id` + `items[]` 结构化对象 | 嵌套 BaseModel + `json_schema` | API Key | V1 `extract-order-lines`；Ops 无对等嵌套例 | `extract-nested-order-lines` |
| 用 Literal 封闭分类客服工单 | `label ∈ 固定集合` + 简短 reason | `Literal` schema | API Key | V1 `classify-ticket`；Ops `classify-support-ticket` | `classify-ticket-literal` |
| 对提取结果做业务侧校验 | 合法金额通过、负金额被拦截并打印原因 | Pydantic `Field(ge=…)` / `model_validate` | 无 Key | V1 `validate-record`；Ops `validated-pricing-tool`（偏工具） | `validate-extracted-record` |
| 短会议稿收成固定条数要点 | 恰好 N 条中文要点列表 | Prompt + 可选 structured `bullets: list[str]` | API Key | V1 `summarize-notes`；Ops `summarize-meeting-notes` | `summarize-fixed-bullets` |
| 长文分块摘要再合并 | 分段 `.batch()` 后合并待办/要点，无虚构项 | `Runnable.batch` + merge prompt | API Key | V1 `summarize-notes`（有）；Ops 仅短文 | `map-merge-meeting-actions` |
| 按页加载文本层 PDF 并保留页码 | 每页 `Document`，metadata 含 page | 现代 loader（见 §7）；演示可用自写 `BaseLoader`+`pypdf` | 本地 PDF fixture | V1 `pdf-pages`；Ops `pdf-paged-search`（偏 RAG） | `load-pdf-pages-local` |
| 加载 Markdown 文件为 Document 并保留标题元数据 | 按标题切分后的 Document 列表 | 读文件 + `MarkdownHeaderTextSplitter` | 无 Key | V1 `split-markdown`（内嵌字符串，非文件 IO 完整操作）；Ops 同 | `load-markdown-headers` |
| 加载 DOCX 并打印正文预览 | 从 `.docx` 得到可打印文本 Document | `DoclingLoader` / `UnstructuredLoader` / `python-docx` 自写 loader | 本地 DOCX；Docling 可本地 | **两仓库均无** | `load-docx-preview` |
| 将 CSV 每行转为 Document（列→键值） | N 行 → N 个 Document，可选 metadata 列 | 自写 `BaseLoader`+`csv` 或维护中的 partner loader | 本地 CSV fixture | **两仓库均无**（community `CSVLoader` 已日落） | `load-csv-rows` |
| 从含表 PDF/HTML 抽出表格为结构化行 | 打印表头 + 若干行 dict / Pydantic 列表 | Docling 表结构 / Unstructured Table 元素 / pdfplumber 自管 | 本地表格式 PDF；可无 Key 仅解析 | **两仓库均无** | `extract-pdf-table-rows` |
| 扫描件 PDF 本地 OCR 成可选中文本 | OCR 后页文本非空，可再结构化抽取 | `PyMuPDF4LLMLoader(use_ocr=True)` + RapidOCR/Tesseract；或 Unstructured hi_res | OCR 引擎安装；扫描 fixture | V1 仅 `screenshot-fields`（视觉，非文档 OCR）；Ops 明确声明不支持扫描件 | `ocr-scanned-pdf-local` |
| PDF/文本 → 端到端结构化发票/表单字段 | 加载文档 + `with_structured_output(Invoice)` 打印 JSON | Loader + structured output | API Key + fixture | **无完整「加载→抽取」一体案例**（提取与加载分属不同域） | `pdf-to-invoice-fields` |
| 长文分块结构化抽取并合并去重 | 每块 `ExtractionData`，合并 `key_developments` | splitter + `.batch()` + 合并逻辑 | API Key | **无**（官方 how-to 有，画廊无） | `chunked-batch-extract` |
| 目录下批量处理多份同构文档 | 遍历目录，每文件一条结构化结果或失败原因 | `pathlib` + 循环/batch + 错误隔离 | API Key + 多样本目录 | **无** | `batch-folder-extract` |
| 清洗：规范化空白、统一日期/金额字段 | 原始抽取 → 清洗后 schema 再校验通过 | 纯 Python 转换 + Pydantic | 无 Key（或 mock） | 弱：仅有校验，无清洗流水线 | `clean-normalize-extract` |
| Agent 以 `response_format` 返回结构化提取 | `create_agent(..., response_format=Contact)`，读 `structured_response` | `langchain.agents.create_agent` + Provider/ToolStrategy | API Key | **extraction 域无**（属 1.x 新主路径） | `agent-response-format-extract` |

任务行数：17（≥12）。

---

## 3. 分类建议

建议 V2 将该域定为 outcome domain（与 Ops 一致），名称：**文档处理与信息提取**。

| 字段 | 建议 |
|---|---|
| `domain` | `extraction` |
| `group` | 见下表 |
| `level` | `basic`（单文件、单模型调用、本地可跑通）/ `standard`（多步或需外部 Key）/ `advanced`（OCR、批量、长文合并、Agent response_format） |

**建议 groups（可微调命名，保持「一件事」粒度）**：

| group id | 名称 | 放入什么 |
|---|---|---|
| `load` | 文档加载与解析 | PDF / MD / DOCX / CSV 加载、页码与标题元数据 |
| `table` | 表格与结构化表数据 | PDF 表、CSV 行、表→Pydantic |
| `ocr` | OCR 与扫描件 | 本地 OCR 插件、云端 Document Intelligence（可选） |
| `extract` | 字段与嵌套抽取 | 基本/嵌套 Pydantic、分块批量抽取、Agent `response_format` |
| `classify` | 分类与校验 | Literal 分类、提取后业务校验、清洗规范化 |
| `rewrite` | 摘要与改写 | 固定条数摘要、map-merge 待办 |

**相对现有 taxonomy 的调整建议**：

- V1 把 `pdf-pages` / `split-*` 放在 `retrieval.prepare`：V2 应在 extraction 增加 **`load`**，避免用户「只想读文件」却进 RAG。
- Ops 的 extraction 仅有 extract/classify/rewrite：**缺 load / table / ocr**；PDF 案例挂在 RAG。建议拆清「加载结果」与「检索问答」。
- 截图视觉抽字段可留在 multimodal，但 OCR 扫描 PDF 应属本域 `ocr`，避免用户找不到。

---

## 4. 重要官方来源

均已实际打开查阅（2026-12-14）：

| URL | 用途 |
|---|---|
| https://docs.langchain.com/oss/python/integrations/document_loaders | Document loaders 总览；明确 **community 的 PyPDF/CSV/Text 等不应再用于新工作**；推荐 Docling / Unstructured 等 partner 包 |
| https://docs.langchain.com/oss/python/integrations/document_loaders/docling | `DoclingLoader`：PDF/DOCX 等布局与表格友好解析；`DOC_CHUNKS` / `MARKDOWN` 导出模式 |
| https://docs.langchain.com/oss/python/integrations/document_loaders/unstructured_file | `UnstructuredLoader`（`langchain-unstructured`）：多格式；本地 vs `partition_via_api` |
| https://docs.langchain.com/oss/python/langchain/structured-output | Agent 侧 `create_agent(response_format=...)`；`ProviderStrategy` / `ToolStrategy`；`structured_response` |
| https://docs.langchain.com/oss/python/langchain/models | 模型级 `with_structured_output`；Pydantic / TypedDict / JSON Schema；`method` 与 `include_raw` |
| https://reference.langchain.com/python/langchain-core/language_models/chat_models/BaseChatModel/with_structured_output | API 契约：schema 类型、`include_raw`、解析错误与 `ModelRefusalError` |
| https://github.com/langchain-ai/langchain-community/issues/674 | `langchain-community` 日落说明；解释为何 V1/Ops 的 `PyPDFLoader` 路径需迁移 |
| https://github.com/pymupdf/langchain-pymupdf4llm | `PyMuPDF4LLMLoader` Markdown 导出与 `use_ocr` / OCR 插件（扫描件路径） |

补充（长文抽取策略，中文镜像仍可读）：旧版 how-to「extraction long text」——分块 + `.batch()` + 合并；V2 案例应改写为 1.x API，**不要**主推已弃用的 `create_extraction_chain_pydantic` / `load_summarize_chain`（`langchain-classic`）。

---

## 5. 典型完整案例候选

每个候选均为「一件具体事情的最小完整实现」。验证：`local` = 无模型 Key；`external` = 需真实 API；`mock` = 可假模型演示。

### 5.1 `basic-pydantic-extract`（基础入口 · 必须）

- **level**: basic · **group**: extract  
- **完整到什么程度**：单文件脚本；定义 `Contact` Pydantic；`ChatOpenAI.with_structured_output(Contact, method="json_schema")`；固定中文邮件样例；打印 `model_dump_json()`。用户复制即可跑通「基本结构化提取」。  
- **verification**: external  
- **对照**：升级自 V1/Ops 联系人例；标题与 goal 强调「基本结构化提取」入口地位。

### 5.2 `extract-nested-order-lines`

- **level**: basic · **group**: extract  
- **完整到什么程度**：嵌套 `Line` + `Order`；从一句订单备注抽出多行商品；打印 JSON。  
- **verification**: external  
- **对照**：V1 `extract-order-lines`；Ops 缺，应保留为独立标准例。

### 5.3 `classify-ticket-literal`

- **level**: basic · **group**: classify  
- **完整到什么程度**：`Literal[...]` 封闭标签 + reason；输入一句投诉；打印 label。  
- **verification**: external  
- **对照**：V1/Ops 已有，V2 保留并统一 ID/文案。

### 5.4 `load-pdf-pages-local`

- **level**: basic · **group**: load  
- **完整到什么程度**：fixture 文本层 PDF → 每页 Document + page 元数据 → 打印预览。优先 **自写薄 `BaseLoader` + `pypdf`** 或 `DoclingLoader`/`PyMuPDF4LLMLoader`（二选一写清安装）；**禁止**新案例默认 `langchain_community.document_loaders.PyPDFLoader`。  
- **verification**: local  
- **对照**：承接 V1 `pdf-pages`，去掉对已日落 community 导入的依赖。

### 5.5 `load-csv-rows`

- **level**: basic · **group**: load / table  
- **完整到什么程度**：fixture CSV；每行一个 Document（列名:值）；指定 1–2 列进 metadata；打印行数与首行。纯标准库即可，无 Key。  
- **verification**: local  
- **对照**：两仓库缺口。

### 5.6 `load-docx-preview`

- **level**: standard · **group**: load  
- **完整到什么程度**：fixture `.docx` → `DoclingLoader`（或 Unstructured 本地）→ 打印前 N 字与来源 metadata。说明系统依赖/体积。  
- **verification**: local（解析）/ partial（若需 API partition）  
- **对照**：两仓库缺口。

### 5.7 `extract-pdf-table-rows`

- **level**: standard · **group**: table  
- **完整到什么程度**：含简单网格表的 PDF fixture → 解析出表行（Markdown 表或 list[dict]）→ 可选再 `with_structured_output` 成 `TableRow` 列表并打印。  
- **verification**: local（仅解析）或 external（加 LLM 规整）  
- **对照**：两仓库缺口；官方 Docling 强调 TableFormer。

### 5.8 `ocr-scanned-pdf-local`

- **level**: advanced · **group**: ocr  
- **完整到什么程度**：扫描件 PDF fixture；`PyMuPDF4LLMLoader(..., use_ocr=True)`（或文档化的 Unstructured OCR 路径）；断言/打印非空文本；limits 写清引擎安装与 AGPL。  
- **verification**: local（依赖 OCR 二进制）或 partial  
- **对照**：V1 仅视觉截图；Ops PDF 例明确排除扫描件。

### 5.9 `pdf-to-invoice-fields`

- **level**: standard · **group**: extract  
- **完整到什么程度**：**加载**（文本 PDF）→ 拼接或按页送入 → `Invoice` Pydantic 抽取 → 打印字段。一条命令完成「文件进、结构出」。  
- **verification**: external  
- **对照**：现有画廊把 loader 与 extract 拆开，缺最小端到端。

### 5.10 `chunked-batch-extract`

- **level**: advanced · **group**: extract  
- **完整到什么程度**：长文切分 → `extractor.batch(..., max_concurrency=…)` → 合并列表并简单去重 → 打印条数与证据字段。  
- **verification**: external  
- **对照**：官方 long-text extraction 策略；画廊无。

### 5.11 `batch-folder-extract`

- **level**: advanced · **group**: extract  
- **完整到什么程度**：`fixtures/inbox/*.txt`（或 pdf）循环；每文件 Contact 或失败记录；最后汇总成功/失败计数。  
- **verification**: external  
- **对照**：两仓库缺口。

### 5.12 `map-merge-meeting-actions` + `agent-response-format-extract`

- **map-merge**：升级 V1 `summarize-notes` 为 structured 中间结果再合并（避免纯字符串丢字段）。**verification**: external  
- **agent-response-format**：`create_agent(model=..., response_format=Contact)`，从 `structured_response` 取结果——展示 1.x 推荐 Agent 结构化路径。**verification**: external  

案例候选合计：≥8（上表 12 个命名候选）。

---

## 6. 发现的缺口

### 6.1 相对现有两仓库

| 缺口 | 说明 | 优先级 |
|---|---|---|
| CSV / Word 加载 | 完全缺失 | P0 |
| 表格提取 | 无「表→行结构」完整例 | P0 |
| 扫描件 OCR | 仅有多模态截图；PDF OCR 空白 | P0 |
| 加载→抽取一体 | 联系人/订单只喂字符串，无文件入口 | P0 |
| 现代 loader 迁移 | 仍教 `PyPDFLoader`（community）；与官方「勿用于新工作」冲突 | P0 |
| 目录批量抽取 | 无 | P1 |
| 长文分块 structured 抽取 | 摘要有 map-merge；抽取无 batch 合并 | P1 |
| 清洗规范化流水线 | 仅有校验，无规范化转换 | P1 |
| `create_agent` + `response_format` | extraction 域未展示 1.x Agent 结构化出口 | P1 |
| taxonomy 的 load/ocr/table | Ops/V1 groups 偏文本，文件类型入口弱 | P2 |

### 6.2 相对官方能力（画廊未体现或用了过时路径）

- Partner loaders：`langchain-docling`、`langchain-unstructured`、`langchain-pymupdf4llm` 均未进案例。  
- Structured output：`ProviderStrategy` / `ToolStrategy` / `include_raw` / refusal 处理未产品化。  
- 弃用：`create_extraction_chain_pydantic`、`load_summarize_chain`（classic）不应作为 V2 主路径。  
- Community sunset（2026-05）：依赖 `langchain-community` 的 CSV/PDF/Text loader 教学需改写为 partner 包或自写 `BaseLoader`。

### 6.3 最高优先级缺口 Top 5（交付主 Agent）

1. **基本结构化提取独立入口不够「产品化」** —— 虽有联系人例，但需明确为 V2 基础入口，并补「文件→结构」端到端。  
2. **CSV / DOCX 文件加载完全缺失**。  
3. **PDF 表格结构化提取缺失**。  
4. **扫描件 OCR 路径缺失**（与 vision 截图分离）。  
5. **仍绑定已日落的 community `PyPDFLoader`**，与 2026-12 官方口径冲突，必须迁移。

---

## 7. 版本及兼容性注意事项

| 主题 | 注意 |
|---|---|
| 运行时 | Python `>=3.11`；LangChain / LangGraph **1.x**（查阅：`langchain` 1.6.0 线）。 |
| 结构化输出 | 优先 `model.with_structured_output(Pydantic, method="json_schema")`（OpenAI 等）；Agent 用 `create_agent(..., response_format=Schema)`，读 `structured_response`。`ProviderStrategy(strict=…)` 需注意 `langchain>=1.2` 文档约束。 |
| 过时 API | 避免新案例使用：`AgentExecutor`、`create_extraction_chain_pydantic`、`load_summarize_chain`、旧 LCEL 碎片教程作为唯一路径。摘要/抽取用 Prompt + structured + `.batch()` 自管。 |
| Document loaders | **不要**在新案例默认 `from langchain_community.document_loaders import PyPDFLoader/CSVLoader/TextLoader`。可选：`langchain-docling`、`langchain-unstructured`、`langchain-pymupdf4llm`，或薄封装 `pypdf`/`csv`/`python-docx` 的自定义 `BaseLoader`。 |
| OCR | `PyMuPDF4LLM`：注意 **AGPL**；`use_ocr` 依赖 RapidOCR/Tesseract/PaddleOCR。Unstructured 本地需系统依赖（tesseract、poppler 等）；API 模式需 `UNSTRUCTURED_API_KEY`。 |
| Docling | 本地可跑；大模型/GPU 可选；首次可能下载权重；与 RAG 例中的 `langchain_classic` 链解耦，V2 案例只用 loader + 自有抽取。 |
| 验证分层 | `local`：loader/CSV/校验/清洗；`external`：LLM 抽取/分类/摘要；`partial`：OCR 视本机引擎；勿把「需 Key」标成 local。 |
| 与 V1/Ops 共存 | 可复用样例文案与 fixture 思路，但 **代码导入路径与包约束按 1.x + partner 重写**；案例 ID 建议新体系，related 可链旧 ID 说明演进。 |

---

## 附录：现有资产速查（只读）

| 仓库 | 与本域相关案例 |
|---|---|
| V1 | `extract-contact`, `extract-order-lines`, `classify-ticket`, `validate-record`, `summarize-notes`, `rewrite-reply`；加载/切分在 retrieval：`pdf-pages`, `split-markdown`, `split-long-text`；视觉近似 OCR：`screenshot-fields` |
| Ops | `extract-contact-email`, `classify-support-ticket`, `summarize-meeting-notes`；PDF 在 rag：`pdf-paged-search` |

**结论**：文本级抽取/分类/短摘要已有骨架；**文件类型广度、表格、OCR、批量、现代 loader、加载→抽取一体** 是 V2 本域主增量。

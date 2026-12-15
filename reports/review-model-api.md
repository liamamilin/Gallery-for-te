# 独立质量审查：model-api

- **审查日期**：2026-12-15
- **审查角色**：独立质量审查 Agent（不沿用建设组自评）
- **根目录**：`Gallery_Taxonomy/model-api/`
- **包范围**：anthropic, google-genai, litellm, ollama, openai
- **检查项**：结构完整性、案例独立可运行、verification 诚实、中文+术语、meta.description 用途介绍、基础入口、抽查代码准确性
- **方法**：目录/JSON/VERIFY/logs/bundle 交叉核对；抽查复跑 anthropic / google-genai mock 示例与 openai `error_retry_backoff`；Ollama `/api/tags` 可达性探测。**未**批量重跑全部 local 案、**未**启动各站 `npm run dev` 点击验收、**未**大规模改代码。

## 总判

五包脚手架齐全（`content/` + `examples/` + `scripts/build_content.py` + `site/` + `reports/VERIFY.md` + logs），案例 JSON ↔ 示例脚本 ↔ logs **1:1**，bundle 与磁盘案例 ID 对齐。  
**VERIFY / case.status 层**：ollama / litellm / openai（多数）对 local / mock 边界披露较好；anthropic / google-genai 全 mock 在 JSON 与 VERIFY 中**诚实**。  
**网站呈现层存在跨包严重问题**：`mock` 被显示成「未验证」、`meta.description` 未进 bundle/首页、五站 `index.html` 仍为 LangChain 模板标题。另有若干命名/ mock 路径未触达宣称 API 的中高优先级问题。

| 项 | 结论 |
|---|---|
| 总体 | **有条件通过（须先修呈现层诚实度）** |
| 案例合计 | 42（8+8+8+9+9） |
| **P0** | **2**（UI 把 mock 标成「未验证」；五站 HTML 仍为 LangChain 品牌） |
| **P1** | **4** |
| **P2** | 若干（文案厚度、空 taxonomy group、versions 钉不牢等） |

---

## 严重问题

### P0-1. 全包站点：`verification.status=mock` 在 UI 显示为「未验证」

- **位置**：五包共用同一逻辑，`site/src/main.js` → `verificationBadge()`：
  - `local` →「本地已跑通」
  - `external` →「需 API · 未端到端实测」
  - **其余一律** →「未验证」
- **影响**：anthropic / google-genai **全部 8 案**、openai 的 `error-retry-backoff` / `responses-api-basic` 在站点上被标成「未验证」，与 case JSON / VERIFY（`mock` + 证据日志）直接矛盾。用户只看徽章会以为从未跑过。
- **证据**：bundle 内 `verification_status` 确为 `"mock"`；badge 三元分支无 `mock`/`partial` 分支。首页 stats 也只展示 local/external，不展示 mock 计数（`build_content.py` 已算 `stats.mock` 但未用于 UI）。
- **建议**：徽章增加 `mock → Mock 已跑通`（及 `partial`）；首页 chip 展示 mock 数；`external` 文案与「真云端已测」语义对齐后再用。

### P0-2. 五包 `site/index.html` 仍为 LangChain Gallery V2 模板

- **事实**：五包 `site/index.html` 的 `<title>` 与 `<meta name="description">` 均为「LangChain Gallery V2 / 多 Agent…LangChain / LangGraph…」；`site/package.json` 的 `name` 均为 `langchain-gallery-v2-site`。
- **影响**：浏览器标签、SEO/分享摘要、模板残留直接破坏主题身份；与 `content/meta.json` 中的 OpenAI/Ollama 等用途介绍脱节。
- **建议**：按包替换 title/description；`package.json` name 对齐；可选在 `main.js` 用 bundle title 写回 `document.title`。

---

### P1-1. `meta.description` 写了用途，但未进入 bundle / 首页

- **事实**：五包 `content/meta.json` 均有合格中文用途句（如 OpenAI「调用 Chat Completions、Embeddings、Tools…」）。
- **断裂**：`scripts/build_content.py` 只取 `meta.title` 写入 bundle，**不写 `description`**；首页 hero 用固定英文 kicker + 通用中文套话，**不渲染** `meta.description`。
- **结论**：审查项「meta.description 用途介绍」在**源文件层合格、产品表面层未生效**。
- **建议**：bundle 增加 `description`；hero `<p>` 使用该字段。

### P1-2. anthropic / google-genai：全量 mock，无任何 external/local 实网联调

- **事实**：两包 8/8 `verification.status=mock`；VERIFY 与 versions notes 诚实写明 MockTransport / MockClient。
- **为何仍列 P1**：作为 model-api 主题的官方 SDK 包，任务空间已覆盖 messages / generate_content / tools / vision，但**从未用真实 Key 或兼容网关验证**；对比同主题 openai（Ollama `/v1` local）与 ollama（本机实跑），能力可信度明显偏弱。JSON 层诚实，不等于 Gallery「可复用到真模型」成立。
- **建议**：至少对 `messages-create-basic` / `generate-content-basic` 增加一条 external 或经兼容网关的 local 证据；否则在主题 README 醒目标「仅 Mock 形状验证」。

### P1-3. google-genai：宣称 API 在 mock 验证路径被绕开

| 案例 | 宣称 | mock 实际 |
|---|---|---|
| `image-bytes-describe` | `Part.from_bytes` 多模态 | mock 分支走纯文本 `generate_content`，日志 `OK: image describe (mock 文本路径)`；`limits` 有披露 |
| `function-call-weather` | `Tool` / `FunctionDeclaration` | mock 用自制空 `Tool`/`C` 配置触发 MockModels，**未构造官方 types**；真实分支打印 resp **未断言** function_call |

- **影响**：用户以为「图片字节 / 函数声明」已验证，实际 mock 只验证了 MockClient 分支逻辑。
- **建议**：mock 路径也应构造 `types.Part.from_bytes` / `GenerateContentConfig(tools=…)`（即便底层仍 mock）；或把 verification.note 升格为「未行使 SDK 类型路径」。

### P1-4. openai：`structured-json-schema` 命名与实现不符

- **实现**：`response_format={"type":"json_object"}` + `json.loads`。
- **命名**：case id / title 含 `json-schema` /「结构化」；TASKS 自承「严格 `json_schema` + strict」仍为 ⬜。
- **影响**：检索「json_schema / Structured Outputs」会落到仅 `json_object` 的案例。
- **建议**：改 id/title 为 `structured-json-object`，或补真正的 `json_schema` 案（可标 mock/external）。

---

## 中等问题（P2 摘要）

| ID | 包 | 问题 |
|---|---|---|
| M1 | anthropic | taxonomy `reliability/error` **空 group**（无错误处理案例），域名暗示有入口。 |
| M2 | anthropic / google-genai | `goal`/`explain` 过短（如 goal「一句中文问候。」、explain「主聊天入口。」），中文+术语有，**可复用说明薄**。 |
| M3 | anthropic | `tool-use-weather` 只验首轮 `tool_use`，无 tool result → 二轮；对比 openai 两轮更完整。 |
| M4 | anthropic | `versions.json` 写 `anthropic: 2.20.0` + httpx2，`requirements.txt` 仅为 `>=0.40.0`；本机默认环境曾解析到 1.x 仍可跑 mock，钉版本不牢。 |
| M5 | google-genai | `versions.json` 包版本写 `"pip"`，不可审计。 |
| M6 | litellm | taxonomy domain `proxy` / 案例「OpenAI 兼容」实为 `openai/` + Ollama `/v1`，**未起 litellm proxy**；VERIFY「缺口」已写，taxonomy 命名易误解。 |
| M7 | litellm | `cost-token-helpers`：`completion_cost=0.0` 仍 local OK；note/limits 诚实，但若只扫 status 易当成「成本核算已验证」。 |
| M8 | ollama | `pull-model-dryrun` 在模型已存在时只 `show`；VERIFY/代码诚实，标题仍含 pull，略张。 |
| M9 | openai | `tools-function-calling` 在无 `tool_calls` 时打印 `PARTIAL` 后 **exit 0**；本次日志为真两轮成功，但脚本允许「PARTIAL 假绿」。 |
| M10 | 全包 | 首页英文 kicker `Complete runnable cases` 与「默认中文站点」不完全一致（次要）。 |

---

## 检查维度结论

| 维度 | 结论 |
|---|---|
| **结构完整性** | 五包必备文件齐全；cases/examples/logs 对齐；taxonomy domain/group 映射除 anthropic `error` 空组外均命中。 |
| **案例独立可运行** | 均单命令 `python examples/<snake>.py`；共享 `_gallery_runtime.py`（setup.files 已列，可接受）。mock 包无网可跑（抽查 OK）；local 包依赖本机 Ollama（审查时 `/api/tags` 返回 200）。 |
| **verification 诚实** | **JSON/VERIFY/logs 层**：总体诚实（尤其 openai Responses 强制 mock、ollama 全 local）。**UI 层不诚实（P0-1）**。google-genai 部分 mock 路径未触达宣称 API（P1-3）。 |
| **中文 + 术语** | 标题/goal 以中文为主，保留 `messages.create`、`completion`、`response_format` 等术语；anthropic/google 说明偏电报风。 |
| **meta.description** | 源文件用途介绍合格；**未进网站（P1-1）**；HTML meta 仍是 LangChain（P0-2）。 |
| **基础入口** | openai：chat/embeddings/client 有 basic；ollama：health/list/chat/generate/embeddings 覆盖好；litellm：unified-completion + backend-env；anthropic/google：**全部标 basic**（层次过平），但 messages/generate_content 入口存在。 |
| **代码抽查** | anthropic `messages.create` + MockTransport 形状合理；openai 429 退避与 tools 两轮逻辑正确；litellm fallbacks 日志含主模型 404 后 fallback-ok，可信；google-genai mock 工具/视觉路径弱（见 P1-3）。 |

---

## 分包一句话

| 包 | 一句话结论 |
|---|---|
| **anthropic** | 结构与 mock 证据齐全且 JSON 诚实，但 **全 mock + 站点把 mock 显示成未验证**，说明过薄、缺错误案，真 API 可信度不足。 |
| **google-genai** | 同上全 mock；另 **image/function 案例在 mock 路径未行使宣称的 SDK API**，versions 未钉版本。 |
| **litellm** | 本机 Ollama 后端 8/8 local 较扎实、VERIFY 缺口坦诚；proxy 分类名偏夸、成本案 cost=0 需读 note。 |
| **ollama** | 本机实跑最完整（health/list/chat/generate/stream/embed/compat），验证诚实；pull dry-run 名实略松。 |
| **openai** | 多数经 Ollama `/v1` local 验证且 Responses/429 mock 披露清楚；**structured-json-schema 名实不符**，站点 mock 徽章与 HTML 品牌问题仍在。 |

---

## 建议修复优先级（仅建议，本次未改代码）

1. **P0**：五包 `verificationBadge` 正确映射 `mock`/`partial`；首页展示 mock 统计。  
2. **P0**：五包 `site/index.html`（及 site `package.json` name）去掉 LangChain 残留，对齐各包品牌。  
3. **P1**：`build_content` + hero 接入 `meta.description`。  
4. **P1**：google-genai 收紧 mock 路径使其调用真实 SDK 类型；或降级 verification note。  
5. **P1**：openai 重命名或补真 `json_schema` 案；anthropic/google 争取至少 1 条非 mock 联调证据。  
6. **P2**：删空 taxonomy group、加厚 explain、钉 versions、litellm proxy 命名、tools PARTIAL 非零退出。

---

## 审查范围外

- 未用真实 `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` / `OPENAI_API_KEY` 做云端复跑。  
- 未评估「任务空间是否覆盖够用」（只审既有案例质量）。  
- 未比较五站 CSS/交互一致性以外的视觉设计。

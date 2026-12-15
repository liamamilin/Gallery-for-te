# data-validation 独立质量审查报告

- **审查日**：2026-12-15
- **审查角色**：独立质量审查 Agent（不沿用建设组自评）
- **范围**：`Gallery_Taxonomy/data-validation/{instructor,jsonschema,pydantic,rapidfuzz,tenacity,tiktoken}/`
- **检查项**：结构、案例完整独立、验证诚实、语言精度、description、基础入口、代码抽查
- **原则**：不大规模改代码；本报告仅记录问题

---

## 摘要

| 项 | 结论 |
|---|---|
| 总体 | **有条件通过**（案例本体多可独立跑通；站点层有验证状态误标与空「通用操作」入口） |
| 案例合计 | 70（instructor 9 / jsonschema 10 / pydantic 14 / rapidfuzz 10 / tenacity 14 / tiktoken 13） |
| **P0** | **0** |
| **P1** | **3**（跨包站点问题为主） |
| **P2** | **若干**（见下） |
| 案例脚本抽查实跑 | 除 instructor 外均用包内 `.venv` 或系统 Python 复跑 EXIT 0；instructor 用建设时 `/tmp/...venv` 复跑 Mock EXIT 0，与 VERIFY/`partial` 一致 |
| 伪代码 / 碎片案例 | **未发现** |
| 跨案例隐藏依赖 | **未发现**（无 `_gallery_runtime`；案例自包含） |

---

## 严重问题（P1）

| # | 严重度 | 位置 | 证据 | 建议 |
|---|---|---|---|---|
| 1 | **P1** | `instructor`（及除 `tenacity` 外多数包）`site/src/main.js` → `verificationBadge` | case JSON / VERIFY 诚实标 `partial`（instructor 9/9），但 UI 仅识别 `local`/`external`，其余一律显示 **「未验证」**。`tenacity` 已正确支持 `mock`/`partial`。用户会以为 instructor 完全没跑过。首页 chip 也只有 `local`，不展示 `partial`。 | 对齐 tenacity：badge 增加 `partial`→「部分验证」、`mock`→「本地模拟」；首页可加 `stats.partial` chip。同步 `_shared/gallery-kit`。 |
| 2 | **P1** | 全包顶栏「通用操作」；`jsonschema`/`rapidfuzz` 空 `common` 域 | 顶栏写死 `#/common`。`instructor`/`pydantic`/`tiktoken` **无** common 域 → 点进去「未找到分类」。`jsonschema`/`rapidfuzz` taxonomy 有 common 但 **0 案例**，首页仍渲染「通用操作」区块。与 langchain Round3「空标签充覆盖」同类。 | 无 common 或 0 案例时隐藏导航与首页区块；或补最小案例 / 从 taxonomy 去掉空 common。 |
| 3 | **P1** | `pydantic`/`jsonschema`/`rapidfuzz`/`instructor` 等 hero 文案 | 硬编码「…**用本机模型跑通**…」。这些包多数不依赖本机 LLM；instructor 默认还是 Mock。`tenacity`/`tiktoken` 用「在本机直接跑通」更准确。另：各包 `build_content.py` **未**把 `meta.description` 写入 bundle（shared kit 已支持），站点无法展示包级 description。 | hero 改为中性「在本机跑通」或读 `bundle.description`；`build_content` 对齐 kit 注入 `meta.description`。 |

---

## 按包一句话 + 抽查要点

### instructor（9）— 案例 Mock 诚实，**站点把 partial 打成「未验证」**

- 结构完整；taxonomy 各组均有案；基础入口：单对象抽取 / 列表 / 枚举 / 环境变量齐全。
- VERIFY 与 case 均为 `partial`，limits/README 明确「不假装真实 LLM」——**内容层诚实**。
- 独立复跑：`extract_basic_user_info`、`validation_retry_feedback` Mock EXIT 0，与 log 一致。
- **P1**：见上 badge；包内 `.venv` 为空壳（复现需重建或沿用 `/tmp` 建设 venv）属 P2 运维。

### jsonschema（10）— 本地校验案扎实，**空 common 充门面**

- 基础入口好：`validate` / Draft Validator / 错误收集 / format / check_schema。
- 抽查 `validate_dict_basic`、`llm_tool_args_validate` EXIT 0，VERIFY `local` 可信。
- **P1**：`common/runtime` 0 案仍挂「通用操作」（TASKS 也承认能力叠在 draft 案里）。
- description：用 `goal`（站点可读），包级 meta 有 description 但未进 bundle。

### pydantic（14）— 覆盖面最好的一包，hero「本机模型」不当

- 基础入口齐全：BaseModel 解析、字段约束、嵌套、dump、ValidationError。
- API 为 v2（`model_validate` / `ConfigDict`）；`exc.json()` 为 ValidationError API，非 v1 残留。
- 抽查 `basic_model_parse_dict_json`、`settings_from_env` EXIT 0。
- meta **缺 port**（README/`package.json` 为 4201）— P2。
- 顶栏仍有无效「通用操作」链接 — 并入 P1#2。

### rapidfuzz（10）— 模糊匹配与路由可跑，空 common + 路由案偏「背题」

- 基础入口：ratio 族、extractOne/topk、cutoff、Levenshtein 齐全。
- 抽查 `fuzz_ratio_family`、`route_query_to_tools` EXIT 0；VERIFY 已声明路由描述故意叠词、不冒充语义理解 — **诚实**。
- **P1**：`common/processor` 空域（utils.default_process 仅散落在他案）。
- 案例完整独立，无外网依赖。

### tenacity（14）— 本主题站点与验证标注的标杆

- stop/wait/retry/async/HTTP/LLM-mock/statistics 覆盖完整；`mock` 两例不冒充真实 API。
- 抽查 `fixed_attempts_basic`、`llm_rate_limit_mock` EXIT 0。
- UI 正确区分 local/mock/partial；hero「在本机直接跑通」用语准确。
- 无严重问题；可选 P2：首页仍无 `partial` chip（本包 partial=0，影响小）。

### tiktoken（13）— 编码/预算/chat 估算扎实，导航空 common

- 基础入口：按模型选编码、encode/decode、count、chat messages 估算齐全。
- VERIFY 标明 chat 估算未与 API `usage` 对账 — **诚实**；`chat_message_token_estimate` 中 `NotImplementedError` 为未知模型分支，非半成品。
- 抽查 `basic_encoding_for_model`、`offline_cache_dir` EXIT 0。
- 顶栏「通用操作」无对应域 — 并入 P1#2。

---

## 检查项对照

| 检查项 | 结论 |
|---|---|
| 结构 | 六包均有 content/examples/reports/site/research；taxonomy↔domain/group 一致；空 common 为结构债 |
| 案例完整独立 | 抽查脚本均有 `__main__`、可观察输出；无跨案例 import；fixtures 空但案例不依赖 |
| 验证诚实（内容） | instructor=`partial`、tenacity LLM=`mock`、其余抽查=`local`，与日志/复跑一致 |
| 验证诚实（展示） | **不通过（instructor 等）**：badge 把 partial 显示为「未验证」 |
| 语言精度 | 案例 title/goal/explain 中文为主、API 名保留英文，整体可接受；跨包 hero「本机模型」不当；英文 kicker `Complete runnable cases` 风格不统一 |
| description | 案例侧用 `goal`（站点已支持）；包级 `meta.description` 有文案但 **未进入 bundle** |
| 基础入口 | 六包均有可发现的 basic 最小任务；无「完全找不到第一课」 |
| 代码抽查 | 见上；未发现伪代码冒充实现 |

---

## P2（非阻断，建议顺手修）

| # | 位置 | 说明 |
|---|---|---|
| 1 | 六包 `scripts/build_content.py` | 未写入 `bundle.description`（kit 已有） |
| 2 | `pydantic/content/meta.json` | 缺 `port: 4201` |
| 3 | 多包 `site/src/main.js` | hero-kicker 英文硬编码，与中文站不一致 |
| 4 | `instructor/.venv` | 空目录，不利「按 README 一条龙」复现 |
| 5 | TASKS ⬜ 缺口 | 各包有意未覆盖项已记录，不构成假完成；勿把空 common 留在 taxonomy |

---

## 抽查实跑记录（独立）

| 包 | 案例 | 解释器 | EXIT | 与 VERIFY |
|---|---|---|---|---|
| pydantic | `basic_model_parse_dict_json` | 系统 python3 + pydantic 2.14.0 | 0 | 一致 |
| pydantic | `settings_from_env` | 同上 | 0 | 一致 |
| jsonschema | `validate_dict_basic` / `llm_tool_args_validate` | `.venv` | 0 | 一致 |
| tenacity | `fixed_attempts_basic` / `llm_rate_limit_mock` | `.venv` | 0 | 一致（后者 mock） |
| tiktoken | `basic_encoding_for_model` / `offline_cache_dir` | 系统 python3 | 0 | 一致 |
| rapidfuzz | `fuzz_ratio_family` / `route_query_to_tools` | `.venv` | 0 | 一致 |
| instructor | `extract_basic_user_info` / `validation_retry_feedback` | `/tmp/instructor-gallery-venv-20261214` | 0 | 一致（Mock / partial） |

---

## 审查方法备注

- 以 case JSON + examples + VERIFY/logs + bundle + site 为准，不采信 PROGRESS「done」自评。
- 未启动 Vite 逐页点击；站点问题来自源码与 bundle 静态审查。
- 未要求真实 `OPENAI_API_KEY`；instructor 按声明的 Mock/`partial` 口径验收。

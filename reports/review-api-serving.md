# 独立质量审查：api-serving

- **审查日**：2026-12-15
- **审查角色**：独立质量审查 Agent（不沿用建设组自评）
- **根目录**：`Gallery_Taxonomy/api-serving/`
- **范围包**：fastapi, httpx, ray, sse-starlette, uvicorn, vllm
- **检查项**：结构、案例独立、验证诚实（重点 vllm 无 GPU 不得假 local）、description、基础入口、代码抽查
- **约束**：本轮只出报告，不大规模改代码

---

## 摘要

| 项 | 结论 |
|---|---|
| 总体 | **有条件通过** |
| 案例合计 | 50（9+9+8+8+8+8） |
| **P0** | **0**（**未发现** vLLM 无 GPU 却标 `local`） |
| **P1** | **3** |
| **P2** | **6** |
| 结构 | 六包均具备 `content/` / `examples/` / `site/` / `scripts/build_content.py` / `reports/VERIFY.md`；案例 JSON 与示例 1:1 |
| bundle ↔ examples | 抽查 fastapi / ray / sse-starlette / vllm：`code` 字段与源文件一致 |
| 独立复跑 | fastapi `hello_get`、httpx `sync_get_json`、uvicorn `reload_dev_note`、sse `hello_event_stream`、ray `remote_task_square`/`actor_counter`（需非沙箱）与 VERIFY/logs 对齐 |

### 验证诚实（关键结论）

| 包 | local | unverified | 假 local？ |
|---|---|---|---|
| fastapi | 9 | 0 | 否 |
| httpx | 9 | 0 | 否 |
| uvicorn | 8 | 0 | 否 |
| ray | 8 | 0 | 否（抽查复跑 EXIT 0） |
| sse-starlette | 8 | 0 | 否（抽查复跑 EXIT 0） |
| **vllm** | **1**（`env-probe-vllm`） | **7** | **否** |

vLLM：`require_vllm()` 在无法 import 时打印环境要求并以 **unverified** 落库；日志含 `UNVERIFIED/EXTERNAL` / `未伪造成功`；`versions.json` 写明 macOS 未装。**未把 GPU 推理假标为 local。**

---

## 严重问题（P0 / P1）

### P0

无。

### P1

| # | 位置 | 证据 | 建议 |
|---|---|---|---|
| 1 | `vllm` 首页「基础案例入口」文案 | `site/src/main.js` 写「能独立跑通的最小完整实现」，同时 `featured` 按 `level===basic` 收录；本包 6 个 basic 中仅 `env-probe-vllm` 为 `local`，其余 GPU 案为 `unverified`（虽有「未验证」徽章）。文案与事实张力大。 | 文案改为「基础入口（含环境探测 / 需 GPU 未验证）」；或 featured 优先 `local`，unverified 单独分区。 |
| 2 | `vllm` / `sse-starlette` `levelBadge` | `map` 仅有 `basic/standard/variant/advanced`；案例使用 `intermediate`，UI 显示英文 raw。 | 增加 `intermediate → 中级`，或统一改回 `standard`。 |
| 3 | taxonomy 空 group | `sse-starlette`：`lifecycle/disconnect` 无案例；`vllm`：`server/client` 无案例。域名页已 `filter` 空 group，但 taxonomy 仍暗示有「断开 / 客户端调用」入口。 | 删空 group，或补最小案例；TASKS 与 taxonomy 对齐。 |

---

## P2（非阻断）

| # | 位置 | 说明 |
|---|---|---|
| 4 | ray / sse / vllm 文案厚度 | `goal` 偏短（vllm 均长约 19）；`explain`/`modify` 常仅 1 条。fastapi/httpx/uvicorn 明显更完整。 |
| 5 | 说明型案例占比 | uvicorn：`reload-dev-note` / `workers-multiprocess-note` 只读 Config、不启真 reload/多 worker；vllm：`openai-server-launch-notes` / `guided-decoding-notes` 以打印说明为主。`kind` 已标「说明+可运行」者尚可，但不宜占满「基础」叙事。 |
| 6 | VERIFY 粒度 | fastapi/httpx/uvicorn：逐案命令+退出码+输出摘录；ray/sse/vllm：仅汇总表。不利于二次审计。 |
| 7 | vllm `require_vllm` 退出码 | 无法 import 时仍 `sys.exit(0)` 并打印 `OK:`；状态字段正确，但只看 exit code 会误判「跑通」。 | 建议非零退出或 `UNVERIFIED` 前缀约定写入 VERIFY 说明。 |
| 8 | httpx `streaming-response` | ASGITransport 下常合并为 1 个 chunk（VERIFY 已记 `chunks: 1`）；流式语义演示偏弱。 |
| 9 | sse-starlette 共享 helper | 多案依赖 `_gallery_runtime.build_app` / `gen_hello`；可独立跑，但单文件可读的「最小完整实现」略薄。另有 Starlette `TestClient`/`httpx` 弃用警告。 |

---

## 分项检查

### 结构

六包目录一致：`README.md`、`content/{meta,taxonomy,cases,refs,versions}.json`、`examples/`、`scripts/build_content.py`、`site/`、`reports/VERIFY.md` + `logs/`。无案例缺文件、无孤儿 example（忽略 `_gallery_runtime.py` / `__pycache__`）。

### 案例独立

- fastapi / httpx / uvicorn：示例自包含，互不 import。
- ray / vllm / sse-starlette：仅共享 `_gallery_runtime`（可接受）；未见案例间互相依赖。
- 各案 `run` 均为单文件 `python examples/<id>.py`。

### description / 文案

- 包级 `content/meta.json` 均有清晰 `description`（一句话定位）。
- 案例无独立 `description` 字段（schema 用 `goal` + `explain`）；**A 包** goal/explain 质量合格；**ray / vllm / sse** 偏提纲式（见 P2#4）。

### 基础入口（按 taxonomy / TASKS 常识入口）

| 包 | 期望基础能力 | 覆盖 | 备注 |
|---|---|---|---|
| fastapi | 最小 GET、路径查询、Pydantic body | `hello-get` / `path-query-params` / `pydantic-request-body` | 齐全 |
| httpx | 同步 GET/POST、AsyncClient | `sync-get-json` / `sync-post-json` / `async-client-get` | 齐全 |
| uvicorn | 编程式启动 | `run-asgi-programmatic` | 齐全；reload/workers 为说明案 |
| ray | init + remote task | `ray-init-local` / `remote-task-square` | 齐全；八案全标 basic，层次偏平 |
| sse-starlette | Hello EventSource 流 | `hello-event-stream` | 齐全；缺 disconnect 入口（P1#3） |
| vllm | 环境探测 + 离线 generate / serve 说明 | `env-probe-vllm` + unverified 推理/服务案 | 探测诚实；GPU 入口未本机跑通（已标 unverified） |

### 代码抽查纪要

| 样本 | 结果 |
|---|---|
| fastapi `hello_get.py` | TestClient 双路由；复跑与 VERIFY 一致 |
| httpx `sync_get_json.py` | 本机短生命周期服务 + Client；复跑一致 |
| uvicorn `reload_dev_note.py` | Config(reload=True) 触发 WARNING 且 `reload_dirs` 被清空为 `[]`；与 log/VERIFY **一致**（非陈旧日志） |
| ray `remote_task_square` / `actor_counter` | 非沙箱复跑 EXIT 0，输出匹配 logs |
| sse `hello_event_stream` | 复跑拿到 id/data 行；有 httpx2 deprecation |
| vllm 全案 logs + JSON status | 7×unverified + probe local；脚本含完整 generate 路径，无假成功断言 |

---

## 每包一句话

| 包 | 一句话 |
|---|---|
| **fastapi** | 结构与 VERIFY 最完整，基础路由/Body/DI/SSE/TestClient 入口扎实，案例独立可跑。 |
| **httpx** | 同步/异步/超时/Mock/multipart 覆盖清楚，验证记录扎实；流式案在 ASGI 下 chunk 合并偏弱。 |
| **uvicorn** | 编程式启动与 lifespan/TLS 有真短跑；reload/workers 诚实写成说明案且与运行行为一致。 |
| **ray** | 本地 task/actor/wait/cancel 均标 local 且抽查可复跑；文案与 VERIFY 偏薄、level 全是 basic。 |
| **sse-starlette** | EventSource 主路径可跑且验证为 local；taxonomy 空 `disconnect`、helper 抽离与 `intermediate` 徽章未映射。 |
| **vllm** | **无 GPU 未假 local**（7 unverified + 1 probe）；示例代码完整可复制，但基础入口文案/说明案/文案厚度需收紧。 |

---

## 已排除

| 嫌疑 | 结论 |
|---|---|
| vllm 假 `local` | 未发现；JSON / VERIFY / logs / runtime 一致标 unverified |
| 案例缺 example 或 bundle code 漂移 | 抽查包 0 mismatch |
| 案例互相硬依赖 | 未发现 |
| 首页空 group 刷存在感 | 当前 kit 已按有案例 filter（仍建议清 taxonomy 空组） |

---

## 审查方法备注

- 静态：逐包 cases↔examples、taxonomy 空组、verification 字段、meta description、bundle code 比对。
- 动态：本机复跑 fastapi/httpx/uvicorn/sse；ray 用 `/tmp/gallery-batch-venvs/ray`（需完整权限）；vllm 以 logs+源码路径审查（本机无 vllm wheel）。
- 未启动各包 Vite 前端做点击验收（与多包 VERIFY「未覆盖说明」一致）。

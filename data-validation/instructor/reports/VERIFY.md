# VERIFY：Instructor Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（venv：`/tmp/instructor-gallery-venv-20261214`）
- instructor 1.18.0 / openai 3.68.0 / pydantic 2.14.4 / httpx 0.29.0
- `OPENAI_API_KEY`：**未设置**
- 验证方式：各 `examples/*.py` 在无 Key 时自动使用 `httpx.MockTransport` 假服务
  - **真实执行**：instructor 的 schema 注入、响应解析、Pydantic 校验、`max_retries` reask、流式 partial/iterable 组装
  - **脚本化**：模型回复内容（不能代表真实 LLM 抽取质量）
- 运行目录：`Gallery_Taxonomy/data-validation/instructor/`
- 命令：`python examples/<id_with_underscores>.py`
- 完整 stdout：`reports/logs/<id_with_underscores>.log`

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| extract-basic-user-info | basic | partial | 0 |
| extract-nested-invoice | standard | partial | 0 |
| extract-list-contacts | basic | partial | 0 |
| enum-classify-ticket | basic | partial | 0 |
| validation-retry-feedback | standard | partial | 0 |
| stream-partial-user | standard | partial | 0 |
| stream-iterable-users | standard | partial | 0 |
| openai-compatible-env | basic | partial | 0 |
| mode-json-vs-tools | standard | partial | 0 |

状态约定：本轮一律 `partial`——instructor 管线本地可复现通过，但缺少真实 LLM / 外部网关证据。未将 Mock 记为 `local` 成功，也未伪造 `external`。

## 构建

```text
python3 scripts/build_content.py
# → wrote site/public/content/bundle.json (9 cases, ...)
```

## 文档链接

`content/refs.json` 全部 9 条 URL 于 2026-12-14 请求返回 HTTP 200。

## 网站构建

- `python3 scripts/build_content.py` → `site/public/content/bundle.json`（9 cases, partial=9）
- `npm install --prefix site && npm --prefix site run build` → Vite 构建成功

## 已知限制 / 缺口

- 无真实 `OPENAI_API_KEY` 的 end-to-end 抽取质量验证（故全部为 `partial`，未伪称 `local`/`external` 成功）
- 未覆盖 async、`Mode.JSON_SCHEMA`、Responses API、Anthropic/Gemini、`token_budget`、citation context 校验
- 本轮由单 Agent 在既有 scaffold 上交付（子 Agent 并发调研/建设按 harness 指示未再派生）

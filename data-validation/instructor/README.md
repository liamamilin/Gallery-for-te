# Instructor Gallery

面向 [instructor](https://python.useinstructor.com/) 的 Operation Gallery：按「想完成的事」组织可独立运行的 LLM 结构化输出案例。

- 站点标题：Instructor Gallery
- 本地端口：`4202`
- 包：`instructor`（配合 `openai` + `pydantic`）

## 快速开始

```bash
cd Gallery_Taxonomy/data-validation/instructor
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site
npm run dev   # http://127.0.0.1:4202
```

只跑某个案例：

```bash
# 无 Key → 自动 Mock（验证 instructor 管线，不假装真实 LLM）
python examples/extract_basic_user_info.py

# 真实 OpenAI 兼容服务
export OPENAI_API_KEY=sk-...
export OPENAI_API_BASE=https://api.openai.com/v1   # 可选；也认 OPENAI_BASE_URL
export OPENAI_MODEL=gpt-4o-mini                    # 可选
python examples/extract_basic_user_info.py
```

## 案例一览（9）

| id | 领域 | 做什么 |
|---|---|---|
| `extract-basic-user-info` | 抽取 | 单对象 UserInfo |
| `extract-nested-invoice` | 抽取 | 嵌套发票 + Enum/date |
| `extract-list-contacts` | 抽取 | List / 包装模型多联系人 |
| `enum-classify-ticket` | 抽取 | 工单枚举分类 |
| `validation-retry-feedback` | 校验重试 | max_retries + field_validator |
| `stream-partial-user` | 流式 | create_partial 字段渐进 |
| `stream-iterable-users` | 流式 | create_iterable 逐条 yield |
| `openai-compatible-env` | 客户端 | OPENAI_API_KEY/BASE/MODEL |
| `mode-json-vs-tools` | 客户端 | Mode.TOOLS vs Mode.JSON |

## 验证说明

本轮构建环境**未设置** `OPENAI_API_KEY`。所有案例在 MockTransport 下跑通 instructor 的 schema 注入 / 解析 / 校验 / 重试 / 流式组装，验证状态记为 `partial`（见 `reports/VERIFY.md`）。**不要把 Mock 成功当成真实 LLM 抽取质量证明。**

## 目录

- `content/` — taxonomy、refs、cases、meta
- `examples/` — 可独立运行的 `.py`
- `scripts/build_content.py` — 打包为 `site/public/content/bundle.json`
- `research/` — 任务清单与来源
- `reports/` — 验证记录与日志

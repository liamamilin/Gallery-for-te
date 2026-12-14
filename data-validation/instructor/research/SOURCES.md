# SOURCES：Instructor 操作空间调研来源

调研日期：2026-12-14。TARGET = `instructor`（LLM structured output，Python）。

## 官方文档（已核对可访问）

| 来源 | URL | 用途 |
|---|---|---|
| 文档首页 | https://python.useinstructor.com/ | 能力边界与导航 |
| Quickstart | https://python.useinstructor.com/getting-started/ | 基础抽取、校验、嵌套、流式、多 provider |
| Retrying | https://python.useinstructor.com/concepts/retrying/ | `max_retries` 与 SDK transport retries 区分 |
| Partial | https://python.useinstructor.com/concepts/partial/ | `create_partial` 字段级流式 |
| Iterable | https://python.useinstructor.com/concepts/iterable/ | `create_iterable` 逐条产出 |
| Lists | https://python.useinstructor.com/concepts/lists/ | `List[T]` / `Iterable[T]` |
| OpenAI 集成 | https://python.useinstructor.com/integrations/openai/ | `from_openai`、Mode.TOOLS / JSON / JSON_SCHEMA 等 |
| GitHub | https://github.com/instructor-ai/instructor | 源码与发行说明 |
| PyPI | https://pypi.org/project/instructor/ | 当前版本与依赖 |

## 二次说明

| 来源 | URL | 用途 |
|---|---|---|
| Ivan Leo：from_openai / response_model | https://ivanleo.com/blog/how-does-instructor-work | 理解 patch、schema、reask 链路 |

## 本轮实测包版本

- instructor 1.18.0
- openai 3.68.0
- pydantic 2.14.4

## 环境限制

- 本机构建时 **未设置** `OPENAI_API_KEY`，因此不能声称真实 LLM 抽取通过。
- 离线验证使用 OpenAI 兼容 MockTransport：验证 instructor 管线，不验证模型质量。

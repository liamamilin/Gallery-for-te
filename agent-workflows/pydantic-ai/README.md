# PydanticAI Gallery

面向 **Pydantic AI**（`import pydantic_ai`）的中文 Operation Gallery：按「你想完成的事情」组织完整可运行案例。

## 快速开始

```bash
cd Gallery_Taxonomy/agent-workflows/pydantic-ai
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx   # 或 qwen3.5:2b

# 构建站点内容
python scripts/build_content.py
npm run dev   # http://127.0.0.1:4323
```

确定性本地（不连 LLM）：

```bash
export GALLERY_USE_TEST_MODEL=1
python examples/first_agent_hello.py
# 或
python examples/testmodel_local_smoke.py
```

## 案例一览

| ID | 主题 |
|---|---|
| first-agent-hello | 最小 Agent 问答 |
| tool-weather-agent | `@agent.tool` 查天气 |
| structured-ticket-extract | `output_type` 结构化工单 |
| deps-context-user | `deps` / `RunContext` 注入 |
| multi-tool-agent | 多工具串联 |
| stream-text-chunks | 流式文本收集 |
| system-prompt-dynamic | 动态 system prompt |
| agent-to-agent-handoff | 多 Agent 工具委派 |
| testmodel-local-smoke | TestModel 本地冒烟 |
| model-ollama-openai-compat | OpenAIChatModel 接 Ollama |

## 文档

- `content/CASE_SPEC.md` — 案例 JSON 字段规范
- `content/LOCAL_MODEL.md` — 本地模型与验证口径
- `research/VERIFY.md` — 实跑证据
- `reports/DELIVERY.md` — 交付说明

官方文档：https://ai.pydantic.dev/

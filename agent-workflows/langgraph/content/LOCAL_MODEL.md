# 本地模型验证口径（LangGraph Gallery）

本机 Ollama 可用模型约定（与兄弟 langchain gallery 对齐）：

| 用途 | 模型 | 说明 |
|---|---|---|
| **默认聊天 / 工具调用** | `qwen3.5:9b-mlx` | 本地 9B，端到端优先 |
| 轻量冒烟 | `qwen3.5:2b` | 更快，能力较弱 |

## 接入约定

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
```

需要 LLM 的案例通过 OpenAI 兼容接口连 Ollama；可用环境变量覆盖模型名。

## 验证等级怎么标

- **local**：本机实跑通过（含纯规则 / 确定性脚本，无云 API）。
- **external**：依赖外部云 API 或本机未提供的服务，未在本机端到端实测。
- **mock**：确定性 Mock / 规则「假模型」，不冒充真实模型结果。
- **partial**：代码完整，但本机仅部分路径跑通（如 LLM 不可用）。
- **unverified**：尚未实跑。

# 本地模型验证口径

本机 Ollama OpenAI 兼容接口（2026-12-14）：

| 用途 | 模型 | 说明 |
|---|---|---|
| **默认聊天 / Agent / 工具调用** | `qwen3.5:9b-mlx` | 本地 9B，端到端验证优先用它 |
| 轻量冒烟 | `qwen3.5:2b` | 更快，能力较弱，仅作可选冒烟 |

## 接入约定

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
```

案例通过 `examples/_gallery_runtime.py` 读取上述环境变量，默认使用 `OpenAIModel`（OpenAI 兼容）或可选 `LiteLLMModel` 连接本机 Ollama。

## 验证等级怎么标

- **local**：无外部云 API；用本地 Ollama 实跑通过并记录输出。
- **external**：代码完整、配置正确，但本轮未能完成端到端实跑（例如 Ollama 未就绪）。
- **partial**：导入/初始化/部分步骤通过，完整 Agent run 未成功。
- **mock**：确定性 Mock，不冒充模型实跑。

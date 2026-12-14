# 本地模型验证口径

本机 Ollama 可用模型（2026-12-14 实测）：

| 用途 | 模型 | 说明 |
|---|---|---|
| **默认聊天 / Agent / 工具调用** | `qwen3.5:9b-mlx` | 本地 9B，端到端验证优先用它 |
| 轻量冒烟 | `qwen3.5:2b` | 更快，能力较弱，仅作可选冒烟 |
| 视觉 | `qwen3-vl:8b-instruct-q4_K_M` 或 `yanying-vision:8b` | 多模态案例 |
| Embedding | `bge-m3:latest` 或 `nomic-embed-text:latest` | RAG / 向量检索 |

## 接入约定

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
```

案例默认通过 OpenAI 兼容接口连 Ollama；可用环境变量覆盖模型名。

## 验证等级怎么标

- **local**：无外部云 API；用本地 9B（或纯规则/Mock 确定性脚本）跑通并记录输出。
- **external**：仍保留「云端 OpenAI 等」配置说明，但本轮优先以本地 9B 实跑为准；若仅文档兼容云端而未用本地跑，不得写成本地通过。
- **mock**：确定性 Mock，不冒充模型实跑。

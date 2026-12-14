# 本地模型验证口径

本机 Ollama 可用模型（2026-12-14 `/api/tags`）：

| 用途 | 模型 | 说明 |
|---|---|---|
| **默认聊天 / Agent / 工具调用** | `qwen3.5:9b-mlx` | 本画廊端到端验证默认 |
| 轻量冒烟 | `qwen3.5:2b` | 更快，能力较弱 |
| 确定性冒烟 | `TestModel` / `FunctionModel` | 不发起真实 LLM 请求 |
| Embedding | `bge-m3:latest` / `nomic-embed-text:latest` | 本批案例未强制 |
| 视觉 | `yanying-vision:8b` / `qwen3-vl:8b-instruct-q4_K_M` | 本批案例未覆盖 |

## 接入约定

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export OLLAMA_BASE_URL=http://127.0.0.1:11434/v1
```

案例默认经 `examples/_gallery_runtime.py`：

- `OllamaModel` + `OllamaProvider(base_url=...)`（多数案例）
- `OpenAIChatModel` + `OpenAIProvider(base_url=...)`（`model-ollama-openai-compat`）

强制确定性本地：

```bash
export GALLERY_USE_TEST_MODEL=1
```

## 验证等级怎么标

- **local**：本机 Ollama 或 TestModel 实跑通过并记录输出。
- **external**：需要云端 API；本轮未用本地跑通则不得写 local。
- **mock**：确定性 Mock / TestModel 占位语义，不冒充真实业务回答。
- **partial**：代码完整，但 LLM 不稳定或仅部分路径验证。

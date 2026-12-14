# 本地模型验证口径（CrewAI）

日期：2026-12-14  
锁定包：`crewai==1.15.52`（Python 3.12）

## 本机 Ollama

| 用途 | 模型 | 说明 |
|---|---|---|
| **默认聊天 / Crew / Agent** | `qwen3.5:9b-mlx` | 端到端验证优先 |
| 轻量冒烟 | `qwen3.5:2b` | 更快，能力较弱 |
| Embedding（memory） | `nomic-embed-text:latest` | `memory-crew` 使用 |

## 接入约定

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export CREWAI_DISABLE_TELEMETRY=true
export OTEL_SDK_DISABLED=true
```

两种工厂（`examples/_gallery_llm.py`）：

1. **`gallery_llm()`**：`LLM(model="ollama/<name>", base_url="http://127.0.0.1:11434")`  
2. **`openai_compat_llm()`**：`LLM(model="openai/<name>", base_url=".../v1", custom_openai=True)`

注意：不要把 Ollama 原生 `think=` 塞进 `additional_params`——OpenAI Python SDK 的 `Completions.create()` 不接受该关键字。

## 验证等级

- **local**：本机 Ollama 实跑 EXIT 0，并记录输出摘要  
- **partial**：代码完整，但端到端仅部分成功（如 memory/embed 失败、hierarchical 委派不稳）  
- **external**：需云端 API，本轮未实跑  
- **mock**：确定性 Mock，不冒充模型结果  

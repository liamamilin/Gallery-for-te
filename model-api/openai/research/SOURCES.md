# SOURCES：OpenAI Gallery 调研来源

调研日期：2026-12-14。TARGET = `openai`（官方 Python SDK + API）。

## 官方文档
| 来源 | URL |
|---|---|
| Chat Completions | https://platform.openai.com/docs/api-reference/chat |
| Streaming | https://platform.openai.com/docs/guides/streaming-responses |
| Function calling | https://platform.openai.com/docs/guides/function-calling |
| Structured Outputs | https://platform.openai.com/docs/guides/structured-outputs |
| Embeddings | https://platform.openai.com/docs/api-reference/embeddings |
| Vision | https://platform.openai.com/docs/guides/images-vision |
| Error codes | https://platform.openai.com/docs/guides/error-codes |
| Responses API | https://platform.openai.com/docs/api-reference/responses |
| Python SDK | https://github.com/openai/openai-python |
| Ollama OpenAI 兼容 | https://github.com/ollama/ollama/blob/main/docs/openai.md |

## 本轮环境
- 本机 Ollama 运行中（`qwen3.5:2b`、`nomic-embed-text`、视觉模型等）
- `OPENAI_API_KEY` 未设置 → 优先用 Ollama `/v1`；Responses 等不兼容能力用 Mock

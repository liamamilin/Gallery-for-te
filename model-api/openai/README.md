# OpenAI Gallery

面向 [openai](https://github.com/openai/openai-python) Python SDK 的 Operation Gallery：按任务组织可独立运行的 API 案例。

- 标题：OpenAI Gallery（见 `content/meta.json`）
- 端口：`4301`
- 包：`openai`

## 快速开始

```bash
cd Gallery_Taxonomy/model-api/openai
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site
npm run dev   # http://127.0.0.1:4301
```

运行案例（无官方 Key 时自动探测本机 Ollama `http://127.0.0.1:11434/v1`）：

```bash
python examples/chat_basic_completion.py
python examples/embeddings_cosine_similarity.py
```

## 案例（9）

| id | 做什么 |
|---|---|
| `client-env-resolve` | Key/Base/Model 或 Ollama 解析 |
| `chat-basic-completion` | Chat Completions |
| `chat-stream-tokens` | 流式 token |
| `tools-function-calling` | Function calling |
| `structured-json-object` | json_object |
| `embeddings-cosine-similarity` | 嵌入相似度 |
| `vision-describe-local-image` | 本地图 Vision |
| `error-retry-backoff` | 429 退避（Mock） |
| `responses-api-basic` | Responses API |

验证细节见 `reports/VERIFY.md`。

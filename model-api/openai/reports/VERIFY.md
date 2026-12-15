# VERIFY：OpenAI Gallery

## 环境

- 日期：2026-12-14
- `OPENAI_API_KEY`：**未设置**
- 后端：本机 Ollama OpenAI 兼容 `http://127.0.0.1:11434/v1`
- 聊天模型：`qwen3.5:2b`（思考模型；`content` 空时脚本回退 `reasoning`）
- 嵌入：`nomic-embed-text`（dim=768）
- 视觉：`qwen3-vl:8b-instruct-q4_K_M`
- Python venv：`/tmp/gallery-model-api-venvs/openai`（openai 3.68.0）
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 结果 |
|---|---|---|
| client-env-resolve | local | mode=local |
| chat-basic-completion | local | 非空文本（reasoning 回退） |
| chat-stream-tokens | local | 流式汇总非空 |
| tools-function-calling | local | tool_calls + 两轮补全 |
| structured-json-object | local | 解析 city/temp/unit |
| embeddings-cosine-similarity | local | 同义 0.80 > 无关 0.59 |
| vision-describe-local-image | local | 「纯红色背景图」 |
| error-retry-backoff | mock | 故意 Mock 429 |
| responses-api-basic | mock | Ollama 无 Responses；Mock SDK 形状 |

## 构建

```text
python3 scripts/build_content.py
# → 9 cases, local=7
```

## 缺口

- 无官方云 `OPENAI_API_KEY`：Responses API / 严格 Structured Outputs 未做云端实测
- OpenAI `/v1` 对 `think:false` 支持弱于原生 `/api/chat`
- Batch、Realtime、图像生成未收录

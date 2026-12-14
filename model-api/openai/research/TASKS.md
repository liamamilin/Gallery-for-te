# TASKS：用户想用 OpenAI Python SDK 完成的事

状态：✅ 已建案例，⬜ 未覆盖。

## 对话补全
- ✅ 单轮 Chat Completions → `chat-basic-completion`
- ✅ 流式增量 token → `chat-stream-tokens`
- ⬜ Audio / Realtime 通话

## 工具与结构化
- ✅ Function / Tool Calling 两轮 → `tools-function-calling`
- ✅ `response_format=json_object` → `structured-json-schema`
- ⬜ 严格 `json_schema` + strict（依赖云端模型能力）

## 向量与多模态
- ✅ Embeddings + 余弦相似度 → `embeddings-cosine-similarity`
- ✅ 本地图片 Vision → `vision-describe-local-image`
- ⬜ 图像生成 / 编辑

## 可靠性与新 API
- ✅ 429 退避重试（Mock）→ `error-retry-backoff`
- ✅ Responses API SDK 形状 → `responses-api-basic`
- ✅ 客户端环境解析 → `client-env-resolve`

## 缺口
- 无官方 `OPENAI_API_KEY` 时 Responses / 严格 Structured Outputs 只能 Mock 或 partial。
- Batch API、Assistants 遗留 API、Fine-tuning 未收录。

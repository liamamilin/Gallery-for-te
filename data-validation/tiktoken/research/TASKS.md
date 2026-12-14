# TASKS：用户想用 tiktoken 完成的事

按「用户想完成的事」分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

## 选择与对比编码
- ✅ 按模型名选出对应 encoding，未知模型有兜底 → `basic-encoding-for-model`
- ✅ 对比 r50k / p50k / cl100k / o200k 对同一批文本的 token 开销 → `compare-encodings-on-text`
- ⬜ 列出当前 tiktoken 版本全部已注册 encoding 名（`tiktoken.list_encoding_names()`）的独立浏览型案例（可用 `get_encoding` 覆盖）

## 编码、解码与特殊 token
- ✅ encode / decode 往返，并理解切在 UTF-8 中间的解码行为 → `basic-encode-decode-roundtrip`
- ✅ 查看文本被切成哪些 token（字节、id、字符偏移） → `inspect-token-pieces`
- ✅ 特殊 token：默认拒绝、显式放行、当作普通文本 → `special-tokens-handling`
- ✅ 基于已有编码扩展自定义特殊 token（ChatML 风格） → `custom-encoding-extend`
- ⬜ 从零构造完整自定义 BPE（需自备 merge 表，生产中极少见）

## 计数与预算控制
- ✅ 给任意文本数 token（含对用户输入用 `encode_ordinary`） → `basic-count-tokens`
- ✅ 截断到 token 预算：保留开头 / 结尾 / 两端且不出乱码 → `truncate-to-budget`
- ✅ 批量统计多篇文档并按预算装箱 → `batch-count-documents`
- ✅ 按 token 数切块（带重叠），保证不劈开 UTF-8 字符 → `chunk-text-by-tokens`
- ⬜ 流式/增量计数（边读边计，不把全文载入内存）— 可用 `encode_ordinary` 分段近似，未单独建案

## 对话消息 token 估算
- ✅ 估算 chat messages 的 prompt token（Cookbook 公式） → `chat-message-token-estimate`
- ✅ 按 token 预算裁剪对话历史，保留 system 与最近轮次 → `chat-trim-history`
- ⬜ 与 OpenAI API 返回的 `usage.prompt_tokens` 端到端对照（需 API Key，本库标记为未测）
- ⬜ tools / function calling / vision 多模态消息开销（Cookbook 与模型版本强相关，未收录）

## 运行环境与缓存
- ✅ 用 `TIKTOKEN_CACHE_DIR` 让离线/内网环境可用 → `offline-cache-dir`
- ⬜ 多进程共享缓存目录的锁与并发下载行为深挖（默认缓存已够用）

## 用户要求必覆盖项对照

| 必覆盖主题 | 案例 |
|---|---|
| encoding for model | `basic-encoding-for-model` |
| encode/decode | `basic-encode-decode-roundtrip` |
| count tokens | `basic-count-tokens` |
| truncate to budget | `truncate-to-budget` |
| special tokens | `special-tokens-handling` |
| batch counting | `batch-count-documents` |
| encoding comparison | `compare-encodings-on-text` |
| chat message token estimate | `chat-message-token-estimate` |

# SOURCES：信息来源

均为官方或官方 Cookbook 来源。2026-12-14 以 HTTP 请求确认可访问（均为 200）。案例代码由本机实际运行验证，不直接整段复制文档示例。

| key | 来源 | 用途 |
|---|---|---|
| tiktoken-readme | https://github.com/openai/tiktoken/blob/main/README.md | 安装、`get_encoding` / `encoding_for_model` 入口 |
| tiktoken-core | https://github.com/openai/tiktoken/blob/main/tiktoken/core.py | Encoding API：`encode` / `decode` / special tokens / batch |
| tiktoken-model | https://github.com/openai/tiktoken/blob/main/tiktoken/model.py | 模型名 → 编码映射 |
| tiktoken-load | https://github.com/openai/tiktoken/blob/main/tiktoken/load.py | BPE 下载与 `TIKTOKEN_CACHE_DIR` |
| tiktoken-public | https://github.com/openai/tiktoken/blob/main/tiktoken_ext/openai_public.py | 公开编码定义（r50k / p50k / cl100k / o200k） |
| cookbook-count-tokens | https://github.com/openai/openai-cookbook/blob/main/examples/How_to_count_tokens_with_tiktoken.ipynb | 数 token、chat messages 估算公式 |
| cookbook-developers | https://developers.openai.com/cookbook/examples/how_to_count_tokens_with_tiktoken | 同上 Cookbook 的在线版（标注部分内容可能过时） |
| tiktoken-pypi | https://pypi.org/project/tiktoken/ | 版本与 Requires-Python（本库实测 0.14.0，`>=3.9`） |

## 能力边界（相对这些来源）

- **tiktoken 直接提供**：按名/按模型加载编码、encode/decode、特殊 token 策略、batch 编码、自定义 Encoding（含扩展 special tokens）。
- **需自行实现（库不内置）**：按预算截断且避免半个 UTF-8 字符、按 token 切块带 overlap、chat messages 开销公式、对话历史裁剪、装箱批处理。
- **不属 tiktoken**：非 OpenAI 模型的真实分词器、与 Chat Completions API `usage` 字段的端到端对账（需真实 API Key）。

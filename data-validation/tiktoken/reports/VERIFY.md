# VERIFY：Tiktoken Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（Clang 17.0.0）
- tiktoken：0.14.0（PyPI 当日最新，Requires-Python `>=3.9`）
- OS：macOS arm64（darwin 25.6.0 / reported macOS-26.6.2）
- 网络：首次加载 encoding 依赖本地已有 BPE 缓存；`offline_cache_dir` 用不可达代理模拟断网；refs URL 检查需联网
- 运行方式：在 `tiktoken/` 目录下 `python3 examples/<id_with_underscores>.py`
- 原始输出：`reports/logs/<id>.log`；退出码：`reports/logs/<id>.exit`

## 未覆盖 / 限制

- chat messages 估算采用 OpenAI Cookbook 公式，**未**用真实 Chat Completions API 的 `usage.prompt_tokens` 对账（无 API Key）。
- 网站前端（Vite）已能 `build_content`；本记录以案例脚本与 bundle 构建为准。
- 批量编码耗时随机器波动，不作为通过条件。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [basic-encoding-for-model](#basic-encoding-for-model) | basic | local | 0 |
| [basic-encode-decode-roundtrip](#basic-encode-decode-roundtrip) | basic | local | 0 |
| [basic-count-tokens](#basic-count-tokens) | basic | local | 0 |
| [chat-message-token-estimate](#chat-message-token-estimate) | basic | local | 0 |
| [truncate-to-budget](#truncate-to-budget) | standard | local | 0 |
| [special-tokens-handling](#special-tokens-handling) | standard | local | 0 |
| [batch-count-documents](#batch-count-documents) | standard | local | 0 |
| [compare-encodings-on-text](#compare-encodings-on-text) | standard | local | 0 |
| [inspect-token-pieces](#inspect-token-pieces) | standard | local | 0 |
| [chat-trim-history](#chat-trim-history) | standard | local | 0 |
| [offline-cache-dir](#offline-cache-dir) | standard | local | 0 |
| [chunk-text-by-tokens](#chunk-text-by-tokens) | advanced | local | 0 |
| [custom-encoding-extend](#custom-encoding-extend) | advanced | local | 0 |

## 文档链接检查

`content/refs.json` 全部 URL 于 2026-12-14 请求，均返回 HTTP 200。

## basic-encoding-for-model

- 状态：`local`
- 命令：`python3 examples/basic_encoding_for_model.py`
- 退出码：0
- 完整输出：`reports/logs/basic_encoding_for_model.log`

```text
模型                        编码            来源
gpt-4o                    o200k_base    官方映射
gpt-4o-mini-2024-07-18    o200k_base    官方映射
gpt-4.1                   o200k_base    官方映射
gpt-5                     o200k_base    官方映射
o3                        o200k_base    官方映射
gpt-4                     cl100k_base   官方映射
gpt-3.5-turbo             cl100k_base   官方映射
text-embedding-3-small    cl100k_base   官方映射
claude-sonnet-4           o200k_base    未知模型，兜底 o200k_base
my-private-model          o200k_base    未知模型，兜底 o200k_base

encoding_for_model('gpt-4o') -> o200k_base n_vocab = 200019
未知模型抛出 KeyError： 'Could not automatically map my-private-model to a tokeniser. Please u ...
gpt-4    -> cl100k_base  7 tokens
gpt-4o   -> o200k_base   6 tokens
```

## basic-encode-decode-roundtrip

- 状态：`local`
- 命令：`python3 examples/basic_encode_decode_roundtrip.py`
- 退出码：0
- 完整输出：`reports/logs/basic_encode_decode_roundtrip.log`

```text
[中文] '你好，世界'
   tokens(3) = [177519, 979, 28428]
   往返一致 = True
'👍🏽' -> [82514, 52622, 121]
只解码前 2 个 token：
   decode(默认 replace) = '👍�'
   strict 解码失败： UnicodeDecodeError
```

## basic-count-tokens

- 状态：`local`
- 命令：`python3 examples/basic_count_tokens.py`
- 退出码：0
- 完整输出：`reports/logs/basic_count_tokens.log`

```text
英文短句 ... 10 tokens
中文短句 ... 16 tokens
数字串 ... 11 tokens
Python 代码 ... 14 tokens
空字符串 ... 0
enc.encode 默认会拒绝： Encountered text corresponding to disallowed special token '<|endoftext|>'.
encode_ordinary 计数 = 16
```

## truncate-to-budget

- 状态：`local`
- 命令：`python3 examples/truncate_to_budget.py`
- 退出码：0
- 完整输出：`reports/logs/truncate_to_budget.log`

```text
预算=2：朴素截断 -> 'Token �'（出现 U+FFFD）
预算=2：安全截断 -> 'Token '（2 tokens）
[保留开头] 预算 20 -> 20 tokens
[保留结尾] 预算 20 -> 19 tokens
[头尾各半] 预算 20 -> 20 tokens
预算大于原文时原样返回：OK
```

## special-tokens-handling

- 状态：`local`
- 命令：`python3 examples/special_tokens_handling.py`
- 退出码：0
- 完整输出：`reports/logs/special_tokens_handling.log`

```text
cl100k_base 的特殊 token： ['<|endofprompt|>', '<|endoftext|>', '<|fim_middle|>', '<|fim_prefix|>', '<|fim_suffix|>']
eot_token id = 100257
[默认] ValueError
[disallowed_special=()] 13 个 token，不含 100257
[只放行 EOT，遇到 fim_prefix] ValueError
```

## batch-count-documents

- 状态：`local`
- 命令：`python3 examples/batch_count_documents.py`
- 退出码：0
- 完整输出：`reports/logs/batch_count_documents.log`

```text
文档数 = 2000，token 总数 = 100717，平均 = 50.4，最大 = 140
单篇上限 100 tokens：285 篇超限
按每批 ≤ 2000 tokens 装箱 -> 52 批
```

（脚本内 `assert batched == sequential` 通过；耗时随机器变化，不记入通过条件。）

## compare-encodings-on-text

- 状态：`local`
- 命令：`python3 examples/compare_encodings_on_text.py`
- 退出码：0
- 完整输出：`reports/logs/compare_encodings_on_text.log`

```text
词表大小： r50k=50257、p50k=50281、cl100k=100277、o200k=200019
合计 token：145 / 143 / 111 / 93
中文段：48 / 48 / 26 / 19
```

## chat-message-token-estimate

- 状态：`local`
- 命令：`python3 examples/chat_message_token_estimate.py`
- 退出码：0
- 完整输出：`reports/logs/chat_message_token_estimate.log`
- 说明：Cookbook 估算；未与 API usage 对照

```text
gpt-4o-2024-08-06          估算 prompt tokens = 71
gpt-4o-mini-2024-07-18     估算 prompt tokens = 71
gpt-4-0613                 估算 prompt tokens = 88
gpt-3.5-turbo-0125         估算 prompt tokens = 88
逐条 13+17+27+11=68，+3=71
未知模型： 没有为模型 'claude-sonnet-4' 登记消息开销规则
```

## inspect-token-pieces

- 状态：`local`
- 命令：`python3 examples/inspect_token_pieces.py`
- 退出码：0
- 完整输出：`reports/logs/inspect_token_pieces.log`

```text
hello world→[15339,1917]
12345678→b'123' b'456' b'78'
你好，世界→6 tokens（cl100k_base）
encode_single_token('hello world') -> KeyError
```

## chunk-text-by-tokens

- 状态：`local`
- 命令：`python3 examples/chunk_text_by_tokens.py`
- 退出码：0
- 完整输出：`reports/logs/chunk_text_by_tokens.log`

```text
max_tokens=24, overlap=4 -> 7 块
各块切片数 ≤ 24；overlap=0 时拼接后与原文完全一致
```

## custom-encoding-extend

- 状态：`local`
- 命令：`python3 examples/custom_encoding_extend.py`
- 退出码：0
- 完整输出：`reports/logs/custom_encoding_extend.log`

```text
cl100k_base：24 tokens；cl100k_im：10 tokens
ids 含 100264 / 100265；未放行时 ValueError
```

## chat-trim-history

- 状态：`local`
- 命令：`python3 examples/chat_trim_history.py`
- 退出码：0
- 完整输出：`reports/logs/chat_trim_history.log`
- 说明：估算规则同 Cookbook，未与 API 对照

```text
完整历史：18 条消息，估算 430 tokens
预算 200：保留 8 条，估算 180 tokens
预算 120：保留 5 条，估算 107 tokens
预算 60：保留 3 条，估算 57 tokens
预算过小： system 消息本身（17 tokens）已超过预算 10
```

## offline-cache-dir

- 状态：`local`
- 命令：`python3 examples/offline_cache_dir.py`
- 退出码：0（主进程；空缓存子进程预期失败 returncode=1）
- 完整输出：`reports/logs/offline_cache_dir.log`

```text
缓存文件名 = sha1(URL) = 9b5ad71b2ce5302211f9c61530b329a4922fc6a4
[有缓存 + 不可达代理] OK cl100k_base 100277 [15339, 1917]
[空缓存 + 不可达代理] returncode = 1 | ProxyError ...
```

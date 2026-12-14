# VERIFY：json Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：仅标准库 `json`（requirements.txt 无第三方包）
- 网络：案例不访问外网
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| default-encoder-datetime | local | 0 |
| detect-json-vs-jsonl | local | 0 |
| jsonl-skip-bad-line | local | 0 |
| jsonl-write-read | local | 0 |
| load-dump-file | local | 0 |
| loads-dumps-roundtrip | local | 0 |
| object-hook-tag | local | 0 |
| pretty-indent-ascii | local | 0 |
| sort-keys-separators | local | 0 |

## default-encoder-datetime

- 状态：`local`
- 命令：`python3 examples/default_encoder_datetime.py`
- 退出码：0
- 完整输出：`reports/logs/default_encoder_datetime.log`

```text
{"ts": "2026-12-14T00:00:00+00:00", "tags": ["a", "b"]}
PASS
```

## detect-json-vs-jsonl

- 状态：`local`
- 命令：`python3 examples/detect_json_vs_jsonl.py`
- 退出码：0
- 完整输出：`reports/logs/detect_json_vs_jsonl.log`

```text
json jsonl
PASS
```

## jsonl-skip-bad-line

- 状态：`local`
- 命令：`python3 examples/jsonl_skip_bad_line.py`
- 退出码：0
- 完整输出：`reports/logs/jsonl_skip_bad_line.log`

```text
跳过第 2 行: Expecting value
good [{'ok': True}, {'ok': False}] bad 1
PASS
```

## jsonl-write-read

- 状态：`local`
- 命令：`python3 examples/jsonl_write_read.py`
- 退出码：0
- 完整输出：`reports/logs/jsonl_write_read.log`

```text
[{'id': 0, 'text': 'doc-0'}, {'id': 1, 'text': 'doc-1'}, {'id': 2, 'text': 'doc-2'}]
PASS
```

## load-dump-file

- 状态：`local`
- 命令：`python3 examples/load_dump_file.py`
- 退出码：0
- 完整输出：`reports/logs/load_dump_file.log`

```text
{'model': 'local', 'temp': 0.0}
PASS
```

## loads-dumps-roundtrip

- 状态：`local`
- 命令：`python3 examples/loads_dumps_roundtrip.py`
- 退出码：0
- 完整输出：`reports/logs/loads_dumps_roundtrip.log`

```text
{"role": "user", "content": "你好"}
{'role': 'user', 'content': '你好'}
PASS
```

## object-hook-tag

- 状态：`local`
- 命令：`python3 examples/object_hook_tag.py`
- 退出码：0
- 完整输出：`reports/logs/object_hook_tag.log`

```text
('tool', 'search')
PASS
```

## pretty-indent-ascii

- 状态：`local`
- 命令：`python3 examples/pretty_indent_ascii.py`
- 退出码：0
- 完整输出：`reports/logs/pretty_indent_ascii.log`

```text
{
  "tool": "search",
  "q": "异步扇出"
}
escaped: {"tool": "search", "q": "\u5f02\u6b65\u6247\u51fa"}
PASS
```

## sort-keys-separators

- 状态：`local`
- 命令：`python3 examples/sort_keys_separators.py`
- 退出码：0
- 完整输出：`reports/logs/sort_keys_separators.log`

```text
{"a":1,"b":2}
PASS
```

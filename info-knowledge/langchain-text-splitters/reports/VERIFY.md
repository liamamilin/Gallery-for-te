# VERIFY：langchain-text-splitters Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, formal=0, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| character-separator-split | local | 0 |
| create-documents-meta | local | 0 |
| html-header-split | local | 0 |
| language-js-split | local | 0 |
| markdown-header-split | local | 0 |
| python-code-split | local | 0 |
| recursive-char-split | local | 0 |
| recursive-json-split | local | 0 |

## character-separator-split

- 状态：`local`
- 命令：`python3 examples/character_separator_split.py`
- 退出码：0
- 完整输出：`reports/logs/character_separator_split.log`

```text
chunks=['第一段内容足够长用于演示。\n\n第二段内容同样足够长用于演示。']
PASS
```

## create-documents-meta

- 状态：`local`
- 命令：`python3 examples/create_documents_meta.py`
- 退出码：0
- 完整输出：`reports/logs/create_documents_meta.log`

```text
n_docs=4
meta0={'source': 'demo.md'}
PASS
```

## html-header-split

- 状态：`local`
- 命令：`python3 examples/html_header_split.py`
- 退出码：0
- 完整输出：`reports/logs/html_header_split.log`

```text
n=2
{'Header 1': '产品'} 介绍A
{'Header 1': '产品', 'Header 2': '定价'} 介绍B
PASS
```

## language-js-split

- 状态：`local`
- 命令：`python3 examples/language_js_split.py`
- 退出码：0
- 完整输出：`reports/logs/language_js_split.log`

```text
n_chunks=2
PASS
```

## markdown-header-split

- 状态：`local`
- 命令：`python3 examples/markdown_header_split.py`
- 退出码：0
- 完整输出：`reports/logs/markdown_header_split.log`

```text
n=3
meta0={'Header 1': '总览'}
PASS
```

## python-code-split

- 状态：`local`
- 命令：`python3 examples/python_code_split.py`
- 退出码：0
- 完整输出：`reports/logs/python_code_split.log`

```text
n_chunks=2
class A:
    def f(self):
        return 1
PASS
```

## recursive-char-split

- 状态：`local`
- 命令：`python3 examples/recursive_char_split.py`
- 退出码：0
- 完整输出：`reports/logs/recursive_char_split.log`

```text
n_chunks=9
max_len=50
PASS
```

## recursive-json-split

- 状态：`local`
- 命令：`python3 examples/recursive_json_split.py`
- 退出码：0
- 完整输出：`reports/logs/recursive_json_split.log`

```text
n=5
{"users": {"0": {"id": 0, "name": "u0", "bio": "xxxxxxxxxxxxxxxxxxxx"}, "1": {"i
PASS
```

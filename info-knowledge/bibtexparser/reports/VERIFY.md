# VERIFY：bibtexparser Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, formal=0, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| custom-field-access | local | 0 |
| entries-dict-lookup | local | 0 |
| filter-entry-type | local | 0 |
| latex-decode-middleware | local | 0 |
| library-add-entry | local | 0 |
| parse-file-entries | local | 0 |
| parse-string-basic | local | 0 |
| write-string-roundtrip | local | 0 |

## custom-field-access

- 状态：`local`
- 命令：`python3 examples/custom_field_access.py`
- 退出码：0
- 完整输出：`reports/logs/custom_field_access.log`

```text
doi=10.1000/xyz
url=https://doi.org/10.1000/xyz
PASS
```

## entries-dict-lookup

- 状态：`local`
- 命令：`python3 examples/entries_dict_lookup.py`
- 退出码：0
- 完整输出：`reports/logs/entries_dict_lookup.log`

```text
title=Indexed
PASS
```

## filter-entry-type

- 状态：`local`
- 命令：`python3 examples/filter_entry_type.py`
- 退出码：0
- 完整输出：`reports/logs/filter_entry_type.log`

```text
articles=['x1']
PASS
```

## latex-decode-middleware

- 状态：`local`
- 命令：`python3 examples/latex_decode_middleware.py`
- 退出码：0
- 完整输出：`reports/logs/latex_decode_middleware.log`

```text
title=Café
PASS
```

## library-add-entry

- 状态：`local`
- 命令：`python3 examples/library_add_entry.py`
- 退出码：0
- 完整输出：`reports/logs/library_add_entry.log`

```text
@article{new1,
	title = {新文},
	year = {2024}
}

PASS
```

## parse-file-entries

- 状态：`local`
- 命令：`python3 examples/parse_file_entries.py`
- 退出码：0
- 完整输出：`reports/logs/parse_file_entries.log`

```text
keys=['a', 'b']
PASS
```

## parse-string-basic

- 状态：`local`
- 命令：`python3 examples/parse_string_basic.py`
- 退出码：0
- 完整输出：`reports/logs/parse_string_basic.log`

```text
key=key1 title=Hello
PASS
```

## write-string-roundtrip

- 状态：`local`
- 命令：`python3 examples/write_string_roundtrip.py`
- 退出码：0
- 完整输出：`reports/logs/write_string_roundtrip.log`

```text
keys=['r1']
PASS
```

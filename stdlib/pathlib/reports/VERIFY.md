# VERIFY：pathlib Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：仅标准库 `pathlib`（requirements.txt 无第三方包）
- 网络：案例不访问外网
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| glob-dataset-files | local | 0 |
| iterdir-filter-suffix | local | 0 |
| mkdir-parents | local | 0 |
| parts-stem-suffix | local | 0 |
| path-jail-under-root | local | 0 |
| path-join-resolve | local | 0 |
| read-write-text | local | 0 |
| relative-to-workspace | local | 0 |
| temp-dir-workspace | local | 0 |

## glob-dataset-files

- 状态：`local`
- 命令：`python3 examples/glob_dataset_files.py`
- 退出码：0
- 完整输出：`reports/logs/glob_dataset_files.log`

```text
['a/1.txt', 'b/2.txt']
PASS
```

## iterdir-filter-suffix

- 状态：`local`
- 命令：`python3 examples/iterdir_filter_suffix.py`
- 退出码：0
- 完整输出：`reports/logs/iterdir_filter_suffix.log`

```text
['a.json', 'b.json']
PASS
```

## mkdir-parents

- 状态：`local`
- 命令：`python3 examples/mkdir_parents.py`
- 退出码：0
- 完整输出：`reports/logs/mkdir_parents.log`

```text
fixtures/runs/2026-12-14/trace
PASS
```

## parts-stem-suffix

- 状态：`local`
- 命令：`python3 examples/parts_stem_suffix.py`
- 退出码：0
- 完整输出：`reports/logs/parts_stem_suffix.log`

```text
parts ('data', 'train', 'shard-001.jsonl')
stem shard-001 suffix .jsonl name shard-001.jsonl
PASS
```

## path-jail-under-root

- 状态：`local`
- 命令：`python3 examples/path_jail_under_root.py`
- 退出码：0
- 完整输出：`reports/logs/path_jail_under_root.log`

```text
ok docs/a.txt
blocked path escapes root: ../secrets.txt
PASS
```

## path-join-resolve

- 状态：`local`
- 命令：`python3 examples/path_join_resolve.py`
- 退出码：0
- 完整输出：`reports/logs/path_join_resolve.log`

```text
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/stdlib/pathlib/examples
PASS
```

## read-write-text

- 状态：`local`
- 命令：`python3 examples/read_write_text.py`
- 退出码：0
- 完整输出：`reports/logs/read_write_text.log`

```text
'系统：你是助手\n'
PASS
```

## relative-to-workspace

- 状态：`local`
- 命令：`python3 examples/relative_to_workspace.py`
- 退出码：0
- 完整输出：`reports/logs/relative_to_workspace.log`

```text
fixtures/rel.txt
PASS
```

## temp-dir-workspace

- 状态：`local`
- 命令：`python3 examples/temp_dir_workspace.py`
- 退出码：0
- 完整输出：`reports/logs/temp_dir_workspace.log`

```text
temp agent-a3n_hfjw has out.json
PASS
```

# VERIFY：typing Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：仅标准库 `typing`（requirements.txt 无第三方包）
- 网络：案例不访问外网
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| annotated-tool-meta | local | 0 |
| callable-tool-signature | local | 0 |
| generic-result-box | local | 0 |
| get-args-union-tools | local | 0 |
| literal-tool-status | local | 0 |
| overload-parse-value | local | 0 |
| protocol-llm-client | local | 0 |
| typealias-record-id | local | 0 |
| typeddict-tool-args | local | 0 |

## annotated-tool-meta

- 状态：`local`
- 命令：`python3 examples/annotated_tool_meta.py`
- 退出码：0
- 完整输出：`reports/logs/annotated_tool_meta.log`

```text
origin <class 'typing.Annotated'> args (<class 'str'>, 32)
PASS
```

## callable-tool-signature

- 状态：`local`
- 命令：`python3 examples/callable_tool_signature.py`
- 退出码：0
- 完整输出：`reports/logs/callable_tool_signature.log`

```text
{'q': 'agent', 'n': 5}
PASS
```

## generic-result-box

- 状态：`local`
- 命令：`python3 examples/generic_result_box.py`
- 退出码：0
- 完整输出：`reports/logs/generic_result_box.log`

```text
ok 7
bad parse failed
PASS
```

## get-args-union-tools

- 状态：`local`
- 命令：`python3 examples/get_args_union_tools.py`
- 退出码：0
- 完整输出：`reports/logs/get_args_union_tools.log`

```text
tools: ['calc', 'retrieve', 'search']
union args: (<class 'int'>, <class 'str'>)
PASS
```

## literal-tool-status

- 状态：`local`
- 命令：`python3 examples/literal_tool_status.py`
- 退出码：0
- 完整输出：`reports/logs/literal_tool_status.log`

```text
done
拒绝: weird
PASS
```

## overload-parse-value

- 状态：`local`
- 命令：`python3 examples/overload_parse_value.py`
- 退出码：0
- 完整输出：`reports/logs/overload_parse_value.log`

```text
True 42
PASS
```

## protocol-llm-client

- 状态：`local`
- 命令：`python3 examples/protocol_llm_client.py`
- 退出码：0
- 完整输出：`reports/logs/protocol_llm_client.log`

```text
echo:hi
PASS
```

## typealias-record-id

- 状态：`local`
- 命令：`python3 examples/typealias_record_id.py`
- 退出码：0
- 完整输出：`reports/logs/typealias_record_id.log`

```text
{'id': 'rec-1', 'ok': True}
PASS
```

## typeddict-tool-args

- 状态：`local`
- 命令：`python3 examples/typeddict_tool_args.py`
- 退出码：0
- 完整输出：`reports/logs/typeddict_tool_args.log`

```text
{'query': 'asyncio gather', 'top_k': 3}
缺字段: "missing ['top_k']"
PASS
```

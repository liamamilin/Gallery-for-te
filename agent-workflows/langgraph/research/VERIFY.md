# LangGraph Gallery 实跑验证

- **日期**: 2026-12-14
- **Python**: `/opt/homebrew/bin/python3.12` + `.venv312`
- **依赖**: `langgraph` 1.3.x、`langchain-core`（见 `pip install -r requirements.txt`）
- **日志目录**: `research/logs/*.log`

## 汇总

| 案例 | 退出码 | verification |
|---|---|---|
| basic-linear-graph | 0 | local |
| conditional-intent-router | 0 | local |
| parallel-fan-out-join | 0 | local |
| checkpoint-thread-memory | 0 | local |
| interrupt-approve-refund | 0 | local |
| map-reduce-send | 0 | local |
| stream-updates | 0 | local |
| tool-node-weather | 0 | mock（规则 decide + 真实 ToolNode） |
| retry-until-pass | 0 | local |
| command-goto-update | 0 | local |

## 输出摘录

### basic-linear-graph

```text
OK|#42|VIP
```

### conditional-intent-router

```text
FAQ: 签收后 30 天可退货
TICKET: 已创建人工工单
```

### parallel-fan-out-join

```text
缺货；配送较慢
```

### checkpoint-thread-memory

```text
已记住:用户叫林沫
回忆:用户叫林沫
notes=['用户叫林沫']
```

### interrupt-approve-refund

```text
paused_payload {'action': 'refund', 'amount': 500}
{'amount': 500, 'status': 'refunded:500'}
```

### map-reduce-send

```text
jokes_len=3
- 猫为什么上网？因为抓包。
- 狗写代码总过不了 review：太爱咬人。
- 鱼学游泳？它说：我已经在生产环境了。
best_joke=猫为什么上网？因为抓包。
```

### stream-updates

```text
stream_mode=updates
{'a': {'value': 6, 'trace': 'A'}}
{'b': {'value': 12, 'trace': 'A→B'}}
{'c': {'value': 9, 'trace': 'A→B→C'}}
final={'value': 9, 'trace': 'A→B→C'}
```

### tool-node-weather

```text
天气结果：晴，15°C
tool:get_weather=晴，15°C
```

说明：`ToolNode` 与工具执行真实跑通；`decide` 为规则假模型，故标 **mock**，不冒充 LLM 端到端。

### retry-until-pass

```text
draft=草稿1草稿2完成
attempts=3
passed=True
critique=pass
```

### command-goto-update

```text
HIGH|high|92
LOW|low|40
```

## 未覆盖 / 已知缺口

- 未实跑「真实 Ollama + bind_tools」版 ToolNode Agent（可在 tool-node-weather 上替换 decide）。
- 未收录 SqliteSaver/PostgresSaver 跨进程恢复、子图、time-travel。
- `send-command` 参考链指向官方 Send/Command 文档；若上游改版需复核 URL。

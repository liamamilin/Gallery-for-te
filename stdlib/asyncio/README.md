# Asyncio Gallery

按「用户想完成的事」组织的标准库 `asyncio` 操作案例库，面向 LLM Agent 工程：并发扇出、限流、超时取消、队列流水线、阻塞桥接与流式 chunk。共 **10** 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/stdlib/asyncio
python3 examples/gather_llm_fanout.py
```

仅标准库，无需 `pip install`。批量验证：`python3 scripts/verify_examples.py`。

## 启动网站（端口 4401）

```bash
python3 scripts/build_content.py
npm --prefix site install   # 首次
npm run dev                 # http://127.0.0.1:4401
```

## 目录

- `content/`：taxonomy / refs / versions / meta / cases
- `examples/`：案例代码（id 下划线形式）
- `research/`：TASKS.md、SOURCES.md
- `reports/VERIFY.md`：验证记录

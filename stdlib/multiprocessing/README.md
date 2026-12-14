# Multiprocessing Gallery

按「用户想完成的事」组织的标准库 `multiprocessing` 操作案例库：进程启停、Pool 映射、Queue/Pipe IPC、共享状态、超时终止。共 **9** 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/stdlib/multiprocessing
python3 examples/process_pool_map.py
```

仅标准库。批量验证：`python3 scripts/verify_examples.py`。

## 启动网站（端口 4403）

```bash
python3 scripts/build_content.py
npm --prefix site install   # 首次
npm run dev                 # http://127.0.0.1:4403
```


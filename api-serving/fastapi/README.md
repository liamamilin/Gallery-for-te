# FastAPI Gallery

按「用户想完成的事」组织的 FastAPI 操作案例库，共 9 个独立可运行案例（TestClient / 进程内 ASGI，不占固定端口）。

## 运行案例

```bash
cd Gallery_Taxonomy/api-serving/fastapi
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python examples/hello_get.py
```

## 启动网站（端口 4331）

```bash
python3 scripts/build_content.py
npm --prefix site install   # 首次
npm run dev                 # http://127.0.0.1:4331
```

## 目录

- `content/`：taxonomy、refs、versions、cases
- `examples/`：案例代码（id 下划线形式）
- `research/`：TASKS.md、SOURCES.md
- `reports/VERIFY.md` 与 `reports/logs/`

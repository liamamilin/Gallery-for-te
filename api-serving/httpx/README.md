# HTTPX Gallery

按「用户想完成的事」组织的 HTTPX 操作案例库，共 9 个独立可运行案例。演示用 ASGITransport / MockTransport，不依赖外网。

## 运行案例

```bash
cd Gallery_Taxonomy/api-serving/httpx
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python examples/sync_get_json.py
```

## 启动网站（端口 4333）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev   # http://127.0.0.1:4333
```

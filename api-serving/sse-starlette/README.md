# sse-starlette Gallery

面向 [sse-starlette](https://github.com/sysid/sse-starlette) 的 Operation Gallery：Starlette/FastAPI 上发 Server-Sent Events。

## 启动网站

```bash
cd Gallery_Taxonomy/api-serving/sse-starlette
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4336/

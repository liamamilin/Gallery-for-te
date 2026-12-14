# Uvicorn Gallery

按「用户想完成的事」组织的 Uvicorn 操作案例库，共 8 个独立可运行案例。真实启动用本机回环短生命周期 Server；workers/reload 等以可运行说明案例呈现，避免不可控多进程。

## 运行案例

```bash
cd Gallery_Taxonomy/api-serving/uvicorn
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python examples/run_asgi_programmatic.py
```

`https_ssl_self_signed_note.py` 需要本机 `openssl`。

## 启动网站（端口 4332）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev   # http://127.0.0.1:4332
```

# docker SDK Gallery

docker-py：客户端结构与 daemon 操作（formal）。

验证模式：**formal**。案例数：**8**。

## 启动网站

```bash
cd Gallery_Taxonomy/infra-ops/docker
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4551/

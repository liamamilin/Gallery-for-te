# Ray Gallery

面向 [Ray Core](https://docs.ray.io/) 的 Operation Gallery：本地 ray.init、tasks、actors、object store。

## 启动网站

```bash
cd Gallery_Taxonomy/api-serving/ray
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4335/

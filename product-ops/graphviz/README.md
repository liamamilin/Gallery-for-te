# Graphviz Gallery

Python graphviz：Digraph、布局、渲染与 HTML 标签。

验证模式：**local_preferred**。案例数：**10**。

## 启动网站

```bash
cd Gallery_Taxonomy/product-ops/graphviz
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4515/

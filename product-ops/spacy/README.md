# spaCy Gallery

面向 spaCy NLP：blank Language、规则匹配、组件与 displaCy（正式/结构优先）。

验证模式：**formal**。案例数：**9**。

## 启动网站

```bash
cd Gallery_Taxonomy/product-ops/spacy
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4514/

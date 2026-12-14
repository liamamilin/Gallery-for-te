# Ragas Gallery

面向 [Ragas](https://docs.ragas.io/) 的 Operation Gallery；优先可本地跑的非 LLM 指标，LLM 指标诚实标 external。

## 启动网站

```bash
cd Gallery_Taxonomy/eval-observability/ragas
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4342/

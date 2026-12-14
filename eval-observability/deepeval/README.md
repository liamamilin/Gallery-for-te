# DeepEval Gallery

面向 [DeepEval](https://deepeval.com/) 的 Operation Gallery；本地用自定义 Metric，GEval 等标 external。

## 启动网站

```bash
cd Gallery_Taxonomy/eval-observability/deepeval
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4343/

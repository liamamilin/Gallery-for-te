# OpenTelemetry Gallery

面向 [OpenTelemetry Python](https://opentelemetry.io/docs/languages/python/) 的 Operation Gallery；默认 Console exporter，覆盖 traces/metrics 与类 LLM span。

## 启动网站

```bash
cd Gallery_Taxonomy/eval-observability/opentelemetry
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4346/

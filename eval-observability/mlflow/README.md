# MLflow Gallery

面向 [MLflow Tracking](https://mlflow.org/docs/latest/tracking.html) 的 Operation Gallery；默认本地 file store，不依赖远程 Tracking Server。

## 启动网站

```bash
cd Gallery_Taxonomy/eval-observability/mlflow
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4345/

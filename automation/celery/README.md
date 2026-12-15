# Celery Gallery

Celery：App/任务/Canvas 结构（formal，broker 可选）。

验证模式：**formal**。案例数：**8**。

## 启动网站

```bash
cd Gallery_Taxonomy/automation/celery
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4553/

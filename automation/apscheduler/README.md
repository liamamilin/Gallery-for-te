# APScheduler Gallery

进程内调度：date/interval/cron 与控制。

验证模式：**local_preferred**。案例数：**8**。

## 启动网站

```bash
cd Gallery_Taxonomy/automation/apscheduler
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4554/

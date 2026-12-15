# shutil Gallery

标准库 shutil：复制、移动、归档与 which。

验证模式：**local_preferred**。案例数：**8**。

## 启动网站

```bash
cd Gallery_Taxonomy/automation/shutil
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4552/

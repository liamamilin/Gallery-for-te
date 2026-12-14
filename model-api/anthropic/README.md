# Anthropic Gallery

面向 [Anthropic Messages API](https://docs.anthropic.com/) 的 Operation Gallery；无密钥时用 MockTransport 诚实验证。

## 启动网站

```bash
cd Gallery_Taxonomy/model-api/anthropic
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4302/

# Google GenAI Gallery

面向 [google-genai](https://googleapis.github.io/python-genai/)（Gemini API）的 Operation Gallery；无密钥时 MockClient 诚实验证。

## 启动网站

```bash
cd Gallery_Taxonomy/model-api/google-genai
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4303/

# Langfuse Gallery

面向 [Langfuse](https://langfuse.com/docs) 的 Operation Gallery；无密钥时用本地 Mock 诚实验证结构，有密钥可切 external。

## 启动网站

```bash
cd Gallery_Taxonomy/eval-observability/langfuse
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4344/

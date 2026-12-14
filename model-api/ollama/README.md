# Ollama Gallery

面向本机 [Ollama](https://ollama.com) 的 Operation Gallery。

- 标题：Ollama Gallery
- 端口：`4304`

```bash
cd Gallery_Taxonomy/model-api/ollama
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

请先确保 `ollama serve` 在跑。案例默认使用已下载的本地模型，不会在验证流程里强行拉取超大模型。

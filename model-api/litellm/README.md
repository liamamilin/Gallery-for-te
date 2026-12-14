# LiteLLM Gallery

面向 [LiteLLM](https://docs.litellm.ai/docs/) 的 Operation Gallery。

- 标题：LiteLLM Gallery
- 端口：`4305`

```bash
cd Gallery_Taxonomy/model-api/litellm
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

默认走本机 Ollama（`ollama/<model>`）。也可设置 `OPENAI_API_KEY` / `LITELLM_MODEL`。

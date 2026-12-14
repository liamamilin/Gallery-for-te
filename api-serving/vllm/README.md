# vLLM Gallery

面向 [vLLM](https://docs.vllm.ai/) 的 Operation Gallery。无 GPU 时示例完整可复制，验证状态标 unverified，绝不伪造本机 GPU 成功。

## 启动网站

```bash
cd Gallery_Taxonomy/api-serving/vllm
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/build_content.py
npm install --prefix site && npm run dev
```

浏览器：http://127.0.0.1:4334/

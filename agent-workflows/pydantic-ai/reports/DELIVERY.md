# PydanticAI Gallery 交付报告

## 交付物

路径：`Gallery_Taxonomy/agent-workflows/pydantic-ai/`

| 项 | 状态 |
|---|---|
| taxonomy / versions / refs / CASE_SPEC / LOCAL_MODEL | 已就位 |
| 案例 JSON ≥8 | **10** 个 |
| examples 完整可运行脚本 | 10 + `_gallery_runtime.py` |
| requirements.txt + README | 已就位 |
| research/VERIFY.md | 已就位（含 Ollama 9b 摘录） |
| site 端口 4323 | `npm run dev` |
| build_content.py | 成功写出 bundle.json |
| Python 3.12 venv + pydantic-ai 2.81.0 | 已安装 |

## Taxonomy

agents · tools · structured · deps · streaming · multi · common

## 案例列表

1. first-agent-hello  
2. tool-weather-agent  
3. structured-ticket-extract  
4. deps-context-user  
5. multi-tool-agent  
6. stream-text-chunks  
7. system-prompt-dynamic  
8. agent-to-agent-handoff  
9. testmodel-local-smoke  
10. model-ollama-openai-compat  

## 验证结论

10/10 **local**（本机 Ollama `qwen3.5:9b-mlx` 端到端；`testmodel-local-smoke` 为 TestModel 确定性）。

修正：`agent-to-agent-handoff` 初版子 Agent `output_type=list[str]` 在本地模型上校验失败，改为纯文本输出 + 工具内分行，再实跑通过。

## 启动

```bash
cd Gallery_Taxonomy/agent-workflows/pydantic-ai
source .venv/bin/activate
python scripts/build_content.py
npm run dev   # http://127.0.0.1:4323
```

## 站点脚手架修正

- `main.js`：`h1` / brand 使用 `bundle.title`（PydanticAI Gallery）
- `verificationBadge`：支持 local / external / mock / partial / unverified

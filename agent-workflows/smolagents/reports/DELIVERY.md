# Smolagents Gallery 交付报告

日期：2026-12-14  
路径：`Gallery_Taxonomy/agent-workflows/smolagents/`  
站点端口：4324

## 交付物

- taxonomy / versions / refs / CASE_SPEC / LOCAL_MODEL / verification
- 8 个完整案例（JSON + examples 同源）
- requirements.txt、README.md、research/VERIFY.md、本报告
- 站点 `site/`（Vite），`scripts/build_content.py` 可生成 `bundle.json`
- 品牌标题改为 `bundle.title`；verification 徽章支持 local/external/mock/partial

## API 核实（安装包 smolagents 1.26.0）

- `CodeAgent` / `ToolCallingAgent` / `@tool` / `managed_agents`：真实可用
- `OpenAIModel` 可用；`OpenAIServerModel is OpenAIModel == True`
- `LiteLLMModel` 可用（`openai/<model>` + api_base）
- `LocalPythonExecutor` + `additional_authorized_imports`：导入白名单行为已实测
- 详见 `research/VERIFY.md`

## 验证汇总

全部 8 案例 **local**（本机 Ollama `qwen3.5:9b-mlx`，或无 LLM 的解释器演示）：

| 案例 | 结果摘要 |
|---|---|
| first-code-agent | 210 |
| toolcalling-agent-weather | 上海 22°C，多云 |
| custom-tool-decorator | 机械键盘 399 元 库存 12 可下单 |
| openai-compat-ollama | 323 / 55 |
| multi-step-research | A1,A3,A5 → 225 |
| managed-agents | manager→faq_specialist→faq_lookup |
| stream-agent-logs | FinalAnswerStep(42) |
| restricted-imports-codeagent | math OK / json blocked / authorized OK |

日志：`research/runs/`

## 启动

```bash
source .venv/bin/activate
npm run build:content
npm --prefix site install
npm run dev   # http://127.0.0.1:4324
```

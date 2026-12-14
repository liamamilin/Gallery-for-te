# smolagents API 核实与实跑记录

日期：2026-12-14  
包：`smolagents==1.26.0`（本机 `.venv`，Python 3.12.14）  
模型：Ollama `qwen3.5:9b-mlx` @ `http://127.0.0.1:11434/v1`

## 已核实导出符号

| 符号 | 状态 | 备注 |
|---|---|---|
| `CodeAgent` | OK | `additional_authorized_imports`、`executor_type`、`managed_agents`（经 MultiStepAgent） |
| `ToolCallingAgent` | OK | JSON 工具调用 |
| `tool` / `Tool` | OK | `@tool` 与 Tool 子类 |
| `OpenAIModel` | OK | `api_base` / `api_key` / `model_id` |
| `OpenAIServerModel` | OK | **`OpenAIServerModel is OpenAIModel` 为 True（别名）** |
| `LiteLLMModel` | OK | `openai/<model>` + 同 api_base |
| `AgentMemory` | OK | `get_succinct_steps` / `replay` / `reset` |
| `run(..., stream=True)` | OK | yield `ToolCall` / `ActionStep` / `FinalAnswerStep` 等 |
| `LocalPythonExecutor` | OK | 未授权 `json` → `InterpreterError`；授权后可通过 |
| `BASE_BUILTIN_MODULES` | OK | 含 math/datetime/…，不含 json/os |

## 实跑证据

日志目录：`research/runs/`，汇总见 `research/runs/SUMMARY.txt` 与 `content/verification.json`。

| 案例 | status | 观察 |
|---|---|---|
| first-code-agent | local | Final answer 210 |
| toolcalling-agent-weather | local | get_weather(Shanghai) → 中文总结 |
| custom-tool-decorator | local | SKU-2002 → 可下单 |
| openai-compat-ollama | local | 323 与 55 |
| multi-step-research | local | 上海单合计 225 |
| managed-agents | local | 调用 managed agent `faq_specialist` 与 `faq_lookup` |
| stream-agent-logs | local | stream 最终 42 |
| restricted-imports-codeagent | local | 白名单三段演示（无 LLM） |

## 不臆造

- 未使用未安装 sandbox（E2B/Modal/Docker）冒充本地验证。
- 天气/SKU/FAQ/订单数据为案例内嵌假数据，不冒充外网 API。

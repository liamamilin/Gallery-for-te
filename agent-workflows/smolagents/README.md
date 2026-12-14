# Smolagents Gallery

面向 [Hugging Face smolagents](https://huggingface.co/docs/smolagents) 的 Operation Gallery：按「想完成的事情」组织完整可运行案例。

## 快速开始

```bash
cd Gallery_Taxonomy/agent-workflows/smolagents
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 本地 Ollama（OpenAI 兼容）
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx

# 跑单个案例
python examples/first_code_agent.py

# 构建站点内容并启动（端口 4324）
npm run build:content
npm --prefix site install
npm run dev
```

浏览器打开：http://127.0.0.1:4324/

## 内容结构

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/*.json` | 案例元数据 |
| `examples/*.py` | 完整可运行代码（与网页同源） |
| `content/CASE_SPEC.md` | 案例字段规范 |
| `content/LOCAL_MODEL.md` | 本地模型口径 |
| `research/VERIFY.md` | API 核实 |
| `reports/DELIVERY.md` | 交付报告 |

## 案例一览（8）

1. `first-code-agent` — 最小 CodeAgent 算术
2. `toolcalling-agent-weather` — ToolCallingAgent + 自定义天气工具
3. `custom-tool-decorator` — `@tool` SKU 查询
4. `openai-compat-ollama` — OpenAIModel / LiteLLM 接 Ollama
5. `multi-step-research` — 多步订单汇总
6. `managed-agents` — 主从 managed_agents
7. `stream-agent-logs` — stream + replay 观察中间步骤
8. `restricted-imports-codeagent` — 导入白名单安全边界

## 版本口径

见 `content/versions.json`（当前 `smolagents==1.26.0`）。`OpenAIServerModel` 为 `OpenAIModel` 别名。

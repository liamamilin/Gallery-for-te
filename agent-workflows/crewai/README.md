# CrewAI Gallery

按「你想完成的事情」组织的 CrewAI 操作案例库：完整可运行代码、中文说明、本机 Ollama 验证口径。

## 快速开始

```bash
cd Gallery_Taxonomy/agent-workflows/crewai
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 本机 Ollama
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export CREWAI_DISABLE_TELEMETRY=true

# 跑单个案例
python examples/crew_kickoff_output.py

# 构建网站内容并启动（端口 4325）
npm install --prefix site
npm run dev
```

浏览器打开：http://127.0.0.1:4325/

## 案例一览（9）

| id | 域 | 说明 |
|---|---|---|
| first-sequential-crew | crews | 两 Agent 顺序写短文 |
| crew-kickoff-output | crews | kickoff 取 raw / tasks_output |
| agent-role-goal-backstory | agents | 角色三元组 |
| task-context-chain | tasks | Task.context 传递 |
| hierarchical-manager | process | Process.hierarchical |
| custom-tool-search | tools | @tool / BaseTool |
| simple-flow-state | flows | Flow + state |
| memory-crew | common | memory + embedder（缺 chromadb 时 partial 降级） |
| yaml-style-config | common | Agent(config=dict) 集中配置 |
| llm-ollama-openai-compat | common | OpenAI 兼容本地模型 |

## 版本

见 `content/versions.json`（锁定 `crewai==1.15.52`）。API 以已安装包为准：`Agent` / `Task` / `Crew` / `Process` / `LLM` / `crewai.tools` / `crewai.flow.flow`。

## 文档

- `content/CASE_SPEC.md` — 案例字段规范  
- `content/LOCAL_MODEL.md` — 本地模型口径  
- `reports/DELIVERY.md` — 交付报告  
- `research/VERIFY.md` — 验证总表  

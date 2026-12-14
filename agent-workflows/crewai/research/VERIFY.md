# CrewAI Gallery — 验证总表

日期：2026-12-14  
环境：Python 3.12 venv，`crewai==1.15.52`，本机 Ollama `qwen3.5:9b-mlx`  
原始日志：`research/build-a/run-log.txt`

## API 核对（已安装包）

| 符号 | 导入路径 | 结果 |
|---|---|---|
| Agent / Task / Crew / Process / LLM | `crewai` | OK |
| Process.sequential / hierarchical | `Process` | OK |
| BaseTool / tool | `crewai.tools` | OK |
| Flow / start / listen | `crewai.flow.flow` | OK |
| Crew.memory | Crew 字段 | OK（完整启用需 chromadb） |

## 案例实跑

| 案例 | EXIT | status | 摘要 |
|---|---|---|---|
| llm-ollama-openai-compat | 0 | local | `我是在线的 [OLLAMA-COMPAT]` |
| agent-role-goal-backstory | 0 | local | 西红柿炒鸡蛋 + 三步 |
| first-sequential-crew | 0 | local | 城市骑行通勤短文 |
| task-context-chain | 0 | local | FINAL 含小明/图书馆/数学 |
| crew-kickoff-output | 0 | local | `一折便携，电享城市自由。` |
| custom-tool-search | 0 | local | BaseTool 直调 + 退货期限 |
| simple-flow-state | 0 | local | 杭州 + 断桥残雪趣闻 |
| hierarchical-manager | 0 | local | `周活 1200 人增长 15%` |
| memory-crew | 0（降级） | partial | `MEMORY_PARTIAL` + 两条行动项 |
| yaml-style-config | 0 | local | `role_from_config: 产品说明写手` |

## 已知问题

1. `additional_params={'think': False}` 会触发 OpenAI SDK `unexpected keyword argument 'think'`。  
2. hierarchical / 工具调用案例在本地 9B 上延迟较高（数分钟级）。  
3. `Crew(memory=True)` + ollama embedder 需要 `pip install 'crewai[chromadb]'`。  

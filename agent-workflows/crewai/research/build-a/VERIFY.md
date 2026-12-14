# build-a 验证摘录

详见上级 [`../VERIFY.md`](../VERIFY.md) 与 [`run-log.txt`](run-log.txt)。

## crew-kickoff-output

`type: CrewOutput` / `raw: 一折便携，电享城市自由。`

## llm-ollama-openai-compat

`我是在线的 [OLLAMA-COMPAT]`

## agent-role-goal-backstory

`西红柿炒鸡蛋` + 三步步骤

## first-sequential-crew

城市骑行通勤短文（含绿色出行论述）

## task-context-chain

`FINAL: 小明在社区图书馆义务辅导小学生数学，已经坚持了两年。`

## custom-tool-search

`BASE_TOOL_DIRECT: 运费: 满 99 元包邮...` + `订单完成后 7 日内可退货。`

## simple-flow-state

`STATE_CITY: 杭州` / 断桥残雪趣闻

## hierarchical-manager

`周活 1200 人增长 15%`

## memory-crew

首次失败：`ImportError: OllamaEmbeddingFunction requires chromadb`。  
脚本已改为捕获后降级 `memory=False` 并打印 `MEMORY_PARTIAL`，verification=partial。  
复跑输出：`1. 下周一对客户进行演示。 / 2. 本周五前补齐报价单。`

## yaml-style-config

`role_from_config: 产品说明写手` + 便携手冲卖点句。

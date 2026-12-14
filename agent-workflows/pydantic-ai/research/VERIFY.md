# PydanticAI Gallery 验证记录

日期：2026-12-14  
环境：Python 3.12.14 · pydantic-ai 2.81.0 · Ollama `qwen3.5:9b-mlx`  
命令前缀：`OPENAI_API_BASE=http://127.0.0.1:11434/v1 OPENAI_API_KEY=ollama OPENAI_MODEL=qwen3.5:9b-mlx`

## 汇总

| 案例 | 状态 | 说明 |
|---|---|---|
| first-agent-hello | local | Ollama 问候通过；TestModel 亦可 |
| tool-weather-agent | local | 工具返回深圳小雨 24°C |
| structured-ticket-extract | local | technical / high / ORD-88921 |
| deps-context-user | local | 提到米林与 Pro |
| multi-tool-agent | local | 已发货 + 运费 8.50 |
| stream-text-chunks | local | 14 chunks 拼接完整 |
| system-prompt-dynamic | local | 称呼小明 + 周五 |
| agent-to-agent-handoff | local | 委派后返回笑话；子 Agent 改纯文本 |
| testmodel-local-smoke | local | TestModel 确定性 |
| model-ollama-openai-compat | local | OpenAIChatModel 兼容端点 |

## 摘录

### first-agent-hello

```
你好，很高兴在这里遇见你！作为你的智能助手，我乐意为你解答疑问、撰写内容或协助处理日常任务。
```

### tool-weather-agent

```
深圳今天小雨 24°C 南風 2 級。
```

### structured-ticket-extract

```json
{
  "category": "technical",
  "priority": "high",
  "summary": "订单付款成功但未发货已等待3天需尽快处理",
  "order_id": "ORD-88921"
}
```

### deps-context-user

回复中确认用户「米林」与套餐「Pro」。

### multi-tool-agent

```
订单状态：已发货；收货城市：杭州；预计运费：8.50 元
```

### stream-text-chunks

`chunks=14`，拼接文本完整。

### system-prompt-dynamic

```
小明，这一周辛苦啦，你真的很棒！周五到了，赶紧卸下疲惫，轻松收工去拥抱周末吧～
```

### agent-to-agent-handoff

初版子 Agent `output_type=list[str]` 在 9b 上 ValidationError；改为纯文本 + 按行拆分后通过：

```
为什么企鹅只有肚子是白的？因为手短，洗不到背。
```

### testmodel-local-smoke

```
output: 工具已调用，结果已汇总。
ALLOW_MODEL_REQUESTS: False
```

### model-ollama-openai-compat

```
我已成功连通本地模型。
model: qwen3.5:9b-mlx
base: http://127.0.0.1:11434/v1
```

## API 核对

对照官方文档（ai.pydantic.dev）：

- `Agent` / `run_sync` / `run_stream_sync` / `stream_text`
- `@agent.tool` + `RunContext`
- `deps_type` / `deps=`
- `output_type` + Pydantic 模型
- `@agent.system_prompt`
- `OllamaModel` + `OllamaProvider`
- `OpenAIChatModel` + `OpenAIProvider(base_url=...)`
- `TestModel` + `models.ALLOW_MODEL_REQUESTS`
- 多 Agent：工具内 `await sub_agent.run(..., usage=ctx.usage)`

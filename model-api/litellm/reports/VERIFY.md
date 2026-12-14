# VERIFY：LiteLLM Gallery

## 环境

- 日期：2026-12-14
- 默认后端：`ollama/qwen3.5:2b` + `api_base=http://127.0.0.1:11434` + `extra_body.think=false`
- venv：`/tmp/gallery-model-api-venvs/litellm`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 结果 |
|---|---|---|
| backend-env-resolve | local | 解析到 ollama/qwen3.5:2b |
| unified-completion | local | 非空回复 |
| model-routing-string | local | 路由串生效 |
| fallbacks-on-failure | local | 无效模型 → fallback 成功 |
| retries-num-retries | local | Router num_retries=2 |
| cost-token-helpers | local | token_counter=13；cost=0.0（无价目） |
| openai-compatible-style | local | openai/ + /v1 |
| stream-completion | local | 流式汇总非空 |

## 构建

```text
python3 scripts/build_content.py
# → 8 cases, local=8
```

## 缺口

- 未启动独立 `litellm proxy` 进程 / 负载均衡多副本 / 预算限流 UI
- `completion_cost` 对本地 Ollama 返回 0.0，非云厂商真实计费验证
- 无 `OPENAI_API_KEY` 时未测官方 OpenAI 路由

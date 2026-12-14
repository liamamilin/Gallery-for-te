# VERIFY：Ollama Gallery

## 环境

- 日期：2026-12-14
- Host：`http://127.0.0.1:11434`（本机实跑）
- 聊天：`qwen3.5:2b`（原生 API `think:false`）
- 嵌入：`nomic-embed-text:latest` dim=768
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 结果 |
|---|---|---|
| local-health-check | local | 服务可达，多模型 |
| list-local-models | local | ollama.list 成功 |
| pull-model-dryrun | local | 已存在 → show（未重复 pull） |
| chat-messages-basic | local | 非空 content |
| generate-prompt-basic | local | machine learning |
| chat-stream-tokens | local | 流式汇总非空 |
| options-temperature | local | temp0/1.2 均有文本 |
| embeddings-vectors | local | 2×768 |
| openai-compatible-chat | local | /v1 可用（reasoning 回退） |

## 构建

```text
python3 scripts/build_content.py
# → 9 cases, local=9
```

## 缺口

- 未覆盖 Modelfile 自定义创建、工具调用专项、多模态 chat 细节
- `pull` 在模型已存在时走 show，避免验证流程下载大模型

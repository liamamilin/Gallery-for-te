# VERIFY：vllm

## 环境

- 日期：2026-12-14
- venv：`/tmp/gallery-batch-venvs/vllm`
- 日志：`reports/logs/*.log`

## 汇总

| 案例 | verification | 备注 |
|---|---|---|
| batch-prompts-generate | unverified | OK |
| chat-template-generate | unverified | OK |
| env-probe-vllm | local | OK |
| guided-decoding-notes | unverified | OK |
| offline-generate | unverified | OK |
| openai-server-launch-notes | unverified | OK |
| sampling-params-tune | unverified | OK |
| streaming-generate-concept | unverified | OK |

## 构建

```text
python3 scripts/build_content.py
```


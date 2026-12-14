# 第二轮案例建设 Brief

根目录：`/Volumes/个人资料/2026/开发项目/一次性应用/langchain-gallery-v2`

必读：`content/CASE_SPEC.md`、`content/LOCAL_MODEL.md`、`content/taxonomy.json`、`reports/ROUND1_INTEGRATION.md`

## 每个案例交付

1. `examples/<id_with_underscores>.py` — 完整可独立运行脚本（可 `from _gallery_runtime import apply_ollama_env, chat_model_string`）
2. `content/cases/<id>.json` — 按 CASE_SPEC 填满字段
3. 若需样例数据：仅写 `fixtures/<your-case-id>/...`，勿改他人 fixtures
4. `research/build-<letter>/VERIFY.md` — 每个案例的实际运行命令、退出码、输出摘要、verification status

## 本地模型

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export OPENAI_EMBED_MODEL=bge-m3:latest
```

能跑通的标 `local`（含本地 Ollama）；纯规则无模型标 `local`；失败如实写 `partial`/`unverified`，禁止伪造输出。

## 禁止

- 修改其他建设组的文件
- 修改网站公共 `site/`（本轮不做网站）
- 把 Mock 输出写成真实模型结果

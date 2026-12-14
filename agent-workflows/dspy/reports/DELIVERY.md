# DSPy Operation Gallery 交付报告

**日期**：2026-12-14  
**路径**：`Gallery_Taxonomy/agent-workflows/dspy/`  
**网站端口**：4326  
**语言**：中文（保留英文 API 名）

## 交付物

| 项 | 状态 |
|---|---|
| taxonomy / versions / refs | 完成 |
| CASE_SPEC.md / LOCAL_MODEL.md | 完成 |
| ≥8 完整案例 + examples | **9** 个 |
| requirements.txt / README.md | 完成 |
| research/VERIFY.md | 完成（含 API 核对与实跑） |
| reports/DELIVERY.md | 本文件 |
| `python scripts/build_content.py` | 成功，9 cases，local=9 |
| site `main.js` brand/h1 → `bundle.title` | 已改 |
| verificationBadge local/external/mock/partial | 已改 |

## 分类（按可完成的事情）

1. **signatures** — Signature / Predict  
2. **modules** — Module 组合  
3. **reasoning** — CoT / ReAct / Refine  
4. **optimize** — BootstrapFewShot  
5. **rag** — 假检索 + 生成  
6. **common** — LM / Ollama 配置  

## 案例清单

| id | domain | verification |
|---|---|---|
| first-predict-qa | signatures | local |
| custom-signature-fields | signatures | local |
| module-pipeline | modules | local |
| chain-of-thought-math | reasoning | local |
| react-tool-agent | reasoning | local |
| refine-constrained-output | reasoning | local |
| bootstrap-fewshot-optimize | optimize | local |
| retrieve-then-answer | rag | local |
| configure-ollama-lm | common | local |

## 包与模型

- 锁定：`dspy==3.5.0`（venv 实装）
- LM：`dspy.LM('openai/qwen3.5:9b-mlx', api_base='http://127.0.0.1:11434/v1', api_key='ollama')` **已验证**
- `Assert`/`Suggest` 不可用 → 案例改为 `Refine`

## 启动

```bash
npm --prefix site install
npm run dev   # http://127.0.0.1:4326/
```

## 诚实边界

- RAG 检索为演示假检索，非向量语义检索；生成侧为本机真实 LM。
- 未覆盖 MIPROv2 / 微调等重优化路径（可后续扩展）。

# Round 3 审查修复记录

来源：[独立质量审查](93f11910-7b57-4550-ab06-ce8d373c6b58) → `reports/ROUND3_REVIEW.md`

## P1 修复

| # | 问题 | 处理 |
|---|---|---|
| 1 | 首页空 group 假覆盖 | `site/src/main.js` 仅展示该域已有案例的 group |
| 2 | BM25 community sunset | 新增 `examples/_bm25_local.py`；`bm25-keyword-hit` / `hybrid-bm25-vector-rrf` 去 community；实跑 EXIT 0 且无 DeprecationWarning |
| 3 | CASE_SPEC 元数据漂移 | 补 `content/verification.json`；SPEC 改为 `refs.json` |
| 4 | `standard` 徽章 | `levelBadge` 增加 `standard → 标准` |
| 5 | 流式空 chunk | `stream-chat-tokens-gather`：`think=False` + content/empty 比断言；复核 EXIT 0 |

## P2 已顺手

- `refs.json` 去重 `structured` 双键
- `site/package.json` 改名为 `langchain-gallery-v2-site`
- `sqlite-fixed-query` 标明 LC 前序地基
- `rag-answer-citations` 标题强调引用接地

## 未在本轮做完（Wave2）

审查报告 §「仍未覆盖的重要任务」保留为后续并行建设清单。

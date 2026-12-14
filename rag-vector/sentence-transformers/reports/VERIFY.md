# VERIFY：Sentence Transformers Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（`.venv_gallery`）
- sentence-transformers：6.3.0
- torch：2.14.1
- 设备：cpu
- 批量：`python scripts/verify_examples.py` → **8/8 passed**

## 汇总

| 案例 | verification |
|---|---|
| batch-encode-normalize | local |
| cosine-similarity-pairs | local |
| cross-encoder-rerank | local |
| device-cpu-encode | local |
| encode-basic-embeddings | local |
| encode-prompt-query | local |
| multilingual-similarity | local |
| semantic-search-topk | local |

## 说明

首次运行会从 Hugging Face 下载模型；网络慢时可能超时。本轮在预下载模型后全部本地跑通。

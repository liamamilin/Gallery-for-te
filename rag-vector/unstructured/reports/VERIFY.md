# VERIFY：Unstructured Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（venv `.venv_gallery`）
- unstructured：0.18.32
- lxml：6.2.1
- 备注：需 NLTK punkt_tab；PDF 若 extras 不足走 PARTIAL 分支。设置 NLTK_DATA。
- 批量：`python scripts/verify_examples.py`

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| chunk-by-title-basic | standard | local |
| clean-extra-whitespace | basic | local |
| deps-capability-probe | basic | local |
| element-metadata-fields | basic | local |
| elements-to-dicts | basic | local |
| partition-html-file | basic | local |
| partition-pdf-file | standard | partial |
| partition-plain-text | basic | local |

## 日志

各案例完整输出见 `reports/logs/<id>.log`。


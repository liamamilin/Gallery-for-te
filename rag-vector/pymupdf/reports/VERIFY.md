# VERIFY：PyMuPDF Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（venv `.venv_gallery`）
- pymupdf：1.28.2
- 备注：import pymupdf as fitz；fixture 由案例生成。
- 批量：`python scripts/verify_examples.py`

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| extract-embedded-images | standard | local |
| extract-text-pages | basic | local |
| metadata-read-write | basic | local |
| open-pdf-info | basic | local |
| search-text-hits | basic | local |
| text-dict-blocks | standard | local |
| toc-outline | standard | local |
| write-simple-pdf | basic | local |

## 日志

各案例完整输出见 `reports/logs/<id>.log`。


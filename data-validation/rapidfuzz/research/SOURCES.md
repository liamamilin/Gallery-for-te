# SOURCES：信息来源

调研日期：2026-12-14。案例代码由本机实跑验证，不直接复制文档示例。

| key | 来源 | 用途 |
|---|---|---|
| rapidfuzz-usage | https://rapidfuzz.github.io/RapidFuzz/Usage/index.html | 总览：fuzz / process / distance |
| rapidfuzz-fuzz | https://rapidfuzz.github.io/RapidFuzz/Usage/fuzz.html | ratio / WRatio / QRatio / token_* |
| rapidfuzz-process | https://rapidfuzz.github.io/RapidFuzz/Usage/process.html | extractOne / extract / cdist / score_cutoff |
| rapidfuzz-distance | https://rapidfuzz.github.io/RapidFuzz/Usage/distance/Levenshtein.html | Levenshtein.distance / weights |
| rapidfuzz-github | https://github.com/rapidfuzz/RapidFuzz | 源码与行为细节 |
| rapidfuzz-pypi | https://pypi.org/project/rapidfuzz/ | 版本锁定 3.14.5 |

## 版本注意

- `process.extractOne` 默认 scorer 为 `fuzz.WRatio`；`process.cdist` 默认 scorer 为 `fuzz.ratio`。
- `fuzz.QRatio("", "")` 自 v3 起返回 0。
- 本库全部案例在 Python 3.x + rapidfuzz 3.14.5 上实跑通过。

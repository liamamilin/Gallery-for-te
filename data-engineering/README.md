# data-engineering Operation Galleries

数据工程与分析主题下的 16 个包级 Operation Gallery。脚手架已填满：`content/` + `examples/` + `site/` + `reports/`。

## 包与端口

| 包 | 端口 | 案例数 | 验证 |
|---|---:|---:|---|
| pandas | 4516 | 9 | local |
| pyarrow | 4517 | 8 | local |
| sqlalchemy | 4518 | 8 | local |
| duckdb | 4519 | 9 | local |
| geopandas | 4520 | 8 | formal/analysis（HEAVY） |
| pyspark | 4521 | 8 | formal/analysis（HEAVY） |
| numpy | 4522 | 8 | local |
| scipy | 4523 | 8 | local |
| statsmodels | 4524 | 8 | local |
| scikit-learn | 4525 | 8 | local |
| matplotlib | 4526 | 8 | local |
| seaborn | 4527 | 8 | local |
| plotly | 4528 | 8 | local |
| csv | 4529 | 8 | local（stdlib） |
| zoneinfo | 4530 | 8 | local（stdlib） |
| rasterio | 4531 | 8 | formal/analysis（HEAVY） |

## 启动

```bash
cd Gallery_Taxonomy/data-engineering/<package>
npm --prefix site install
npm run dev
```

## 说明

- HEAVY：`geopandas` / `pyspark` / `rasterio` 仅形式/分析验证，不要求本机 e2e。
- `csv` / `zoneinfo` 仅标准库，无需 pip。
- 生成脚本：`_gen/emit_batch*.py`（可重跑覆盖内容）。

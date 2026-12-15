# data-engineering Galleries — 本轮交付摘要

日期：2026-12-15  
环境：Python 3.10.13；验证 venv `/tmp/de-gallery-venv`

## 总览

- 包数：16
- 案例总数：131（各包 ≥8）
- 本地实跑通过：13 包（除 geopandas / pyspark / rasterio）
- HEAVY formal/analysis：3 包（按约束未做 e2e）

## 实测版本（local 包）

pandas 2.3.3 · pyarrow 25.0.1 · SQLAlchemy 2.0.59 · duckdb 1.5.6 · numpy 2.2.6 · scipy 1.15.3 · statsmodels 0.15.0 · scikit-learn 1.7.2 · matplotlib 3.10.9 · seaborn 0.13.2 · plotly 7.2.0 · csv/zoneinfo stdlib

## HEAVY

- geopandas：formal 6 + analysis 2（需 GEOS/GDAL）
- pyspark：formal 6 + analysis 2（本机无 Java Runtime）
- rasterio：formal 6 + analysis 2（需 GDAL）

## 启动

各包 `npm run dev`，端口见主题 README（4516–4531）。

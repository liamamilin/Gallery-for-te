# VERIFY：geopandas Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：>=3.10

## HEAVY / 形式验证说明

2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| points-geodataframe | basic | formal |
| write-read-geojson | basic | formal |
| buffer-polygons | basic | formal |
| clip-by-mask | standard | analysis |
| dissolve-regions | standard | formal |
| spatial-join-intersects | standard | formal |
| to-crs-reproject | basic | formal |
| plot-geodataframe | basic | analysis |

## points-geodataframe

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/points_geodataframe.py`

## write-read-geojson

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/write_read_geojson.py`

## buffer-polygons

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/buffer_polygons.py`

## clip-by-mask

- 状态：`analysis`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/clip_by_mask.py`

## dissolve-regions

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/dissolve_regions.py`

## spatial-join-intersects

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/spatial_join_intersects.py`

## to-crs-reproject

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/to_crs_reproject.py`

## plot-geodataframe

- 状态：`analysis`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 Geo 栈依赖系统 GDAL/GEOS，本环境跳过实跑。
- 命令：`python examples/plot_geodataframe.py`


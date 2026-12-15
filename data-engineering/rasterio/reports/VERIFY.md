# VERIFY：rasterio Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：>=3.10

## HEAVY / 形式验证说明

2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| write-geotiff | basic | formal |
| open-profile | basic | formal |
| read-band | basic | formal |
| windowed-read | standard | formal |
| crs-and-bounds | basic | formal |
| reproject-array | advanced | analysis |
| mask-raster | advanced | analysis |
| xy-transform | standard | formal |

## write-geotiff

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/write_geotiff.py`

## open-profile

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/open_profile.py`

## read-band

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/read_band.py`

## windowed-read

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/windowed_read.py`

## crs-and-bounds

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/crs_and_bounds.py`

## reproject-array

- 状态：`analysis`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/reproject_array.py`

## mask-raster

- 状态：`analysis`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/mask_raster.py`

## xy-transform

- 状态：`formal`
- 说明：2026-12-15 按任务约束 HEAVY formal-only：未安装重依赖、未做端到端实跑；案例为完整可执行脚本，验证状态为 formal/analysis。 rasterio/GDAL 未在本环境安装；案例完整但仅形式/分析验证。
- 命令：`python examples/xy_transform.py`


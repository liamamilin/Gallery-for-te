# VERIFY：pyarrow Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：>=3.10

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| table-from-arrays | basic | local |
| schema-cast | standard | local |
| parquet-roundtrip | basic | local |
| feather-roundtrip | basic | local |
| csv-write-read | standard | local |
| compute-filter | standard | local |
| dataset-parquet-scan | advanced | local |
| to-pandas-roundtrip | basic | local |

## table-from-arrays

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/table_from_arrays.py`

## schema-cast

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/schema_cast.py`

## parquet-roundtrip

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/parquet_roundtrip.py`

## feather-roundtrip

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/feather_roundtrip.py`

## csv-write-read

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/csv_write_read.py`

## compute-filter

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/compute_filter.py`

## dataset-parquet-scan

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/dataset_parquet_scan.py`

## to-pandas-roundtrip

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/to_pandas_roundtrip.py`


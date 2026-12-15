# VERIFY：zoneinfo Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：>=3.10

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
| zoneinfo-convert | basic | local |
| dst-transition | standard | local |
| now-in-zone | basic | local |
| fromtimestamp-zone | basic | local |
| available-timezones | basic | local |
| zoneinfo-key | basic | local |
| fold-ambiguous | advanced | local |
| cross-zone-delta | standard | local |

## zoneinfo-convert

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/zoneinfo_convert.py`

## dst-transition

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/dst_transition.py`

## now-in-zone

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/now_in_zone.py`

## fromtimestamp-zone

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/fromtimestamp_zone.py`

## available-timezones

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/available_timezones.py`

## zoneinfo-key

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/zoneinfo_key.py`

## fold-ambiguous

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/fold_ambiguous.py`

## cross-zone-delta

- 状态：`local`
- 说明：2026-12-15 本地实跑，退出码 0 并打印 PASS（见 reports/VERIFY.md）。
- 命令：`python examples/cross_zone_delta.py`


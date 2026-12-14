# VERIFY：RapidFuzz Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（独立 venv `.venv`）
- rapidfuzz：3.14.5
- numpy：2.2.6（仅 `process.cdist` 需要）
- 网络：案例运行本身不访问外网
- 运行方式：`.venv/bin/python examples/<id_with_underscores>.py`；批量：`.venv/bin/python scripts/verify_examples.py`
- 机器汇总：`reports/verify_run.json` → **10/10 passed**

## 未覆盖说明

- 未测 Python 3.11+；案例未使用 3.10 以外的语法。
- 前端站点（Vite）未在本轮逐页点检，仅确认 `scripts/build_content.py` 写出 bundle。
- `route-query-to-tools` 的工具描述内嵌了与查询重叠的关键词（配合 `partial_ratio`），演示本地路由管线，不冒充语义理解。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [fuzz-ratio-family](#fuzz-ratio-family) | basic | local | 0 |
| [wratio-qratio](#wratio-qratio) | basic | local | 0 |
| [process-extract-one](#process-extract-one) | basic | local | 0 |
| [process-extract-topk](#process-extract-topk) | basic | local | 0 |
| [score-cutoff-filter](#score-cutoff-filter) | basic | local | 0 |
| [process-cdist-matrix](#process-cdist-matrix) | standard | local | 0 |
| [levenshtein-distance](#levenshtein-distance) | basic | local | 0 |
| [chinese-fuzzy-match](#chinese-fuzzy-match) | standard | local | 0 |
| [dedupe-near-names](#dedupe-near-names) | standard | local | 0 |
| [route-query-to-tools](#route-query-to-tools) | standard | local | 0 |

## fuzz-ratio-family

- 状态：`local`
- 命令：`.venv/bin/python examples/fuzz_ratio_family.py`
- 退出码：0
- 完整输出：`reports/logs/fuzz_ratio_family.log`

```text
== 'fuzzy wuzzy was a bear' vs 'wuzzy fuzzy was a bear' ==
  ratio              90.91
  partial_ratio      93.02
  token_sort_ratio   100.00
  token_set_ratio    100.00
== 'new york mets' vs 'new york mets vs atlanta braves' ==
  ratio              59.09
  partial_ratio      100.00
  token_sort_ratio   59.09
  token_set_ratio    100.00
== 'mariners vs angels' vs 'los angeles angels of anaheim vs seattle mariners' ==
  ratio              35.82
  partial_ratio      61.54
  token_sort_ratio   53.73
  token_set_ratio    100.00
== 'hello world' vs 'hello' ==
  ratio              62.50
  partial_ratio      100.00
  token_sort_ratio   62.50
  token_set_ratio    100.00
PASS
```

## wratio-qratio

- 状态：`local`
- 命令：`.venv/bin/python examples/wratio_qratio.py`
- 退出码：0
- 完整输出：`reports/logs/wratio_qratio.log`

```text
== 大小写：无 processor 时分数会掉；default_process 后可回到满分 ==
  QRatio raw=21.43  QRatio+proc=100.00  WRatio+proc=100.00
== 子串：WRatio 会组合 partial/token 策略，常高于 QRatio ==
  QRatio=66.67  WRatio=90.00
== 空串：QRatio('', '') == 0；ratio 对空串另有约定 ==
  QRatio('', '') = 0.0
PASS
```

## process-extract-one

- 状态：`local`
- 命令：`.venv/bin/python examples/process_extract_one.py`
- 退出码：0
- 完整输出：`reports/logs/process_extract_one.log`

```text
== 默认 WRatio，无预处理 ==
结果: ('Dallas Cowboys', 83.07692307692308, 3)
== 指定 scorer + default_process（大小写/标点归一） ==
结果: ('New York Jets', 100.0, 1)
== 查询与名单完全无关时仍返回最高分项 ==
结果: ('Atlanta Falcons', 0.0, 0)
PASS
```

## process-extract-topk

- 状态：`local`
- 命令：`.venv/bin/python examples/process_extract_topk.py`
- 退出码：0
- 完整输出：`reports/logs/process_extract_topk.log`

```text
== extract Top-3（WRatio + default_process） ==
  ('New York Jets', 100.0, 1)
  ('New England Patriots', 85.5, 4)
  ('New York Giants', 78.57142857142857, 2)
== extract Top-2（ratio，无预处理） ==
  ('Dallas Cowboys', 60.0, 3)
  ('Atlanta Falcons', 28.57142857142857, 0)
PASS
```

## score-cutoff-filter

- 状态：`local`
- 命令：`.venv/bin/python examples/score_cutoff_filter.py`
- 退出码：0
- 完整输出：`reports/logs/score_cutoff_filter.log`

```text
== extractOne：cutoff=80，能命中 alphabet ==
结果: ('alphabet', 93.33333333333333, 3)
== extractOne：cutoff=95，无合格项 → None ==
结果: None
== extract：cutoff=70，只保留高分项 ==
  ('alpha', 100.0, 0)
  ('alphabet', 76.92307692307692, 3)
== fuzz.ratio 自身的 score_cutoff：低于门槛返回 0 ==
  raw=61.54  cutoff90=0.00
PASS
```

## process-cdist-matrix

- 状态：`local`
- 命令：`.venv/bin/python examples/process_cdist_matrix.py`
- 退出码：0
- 完整输出：`reports/logs/process_cdist_matrix.log`

```text
== cdist 默认 scorer=fuzz.ratio ==
type: ndarray
shape: 3 x 3
  apple: apples=90.9, banan=20.0, grape=60.0
  banana: apples=16.7, banan=90.9, grape=18.2
  cherry: apples=16.7, banan=0.0, grape=18.2
== 显式指定 WRatio ==
apple~apples WRatio = 90.90908813476562
PASS
```

## levenshtein-distance

- 状态：`local`
- 命令：`.venv/bin/python examples/levenshtein_distance.py`
- 退出码：0
- 完整输出：`reports/logs/levenshtein_distance.log`

```text
== Levenshtein.distance / normalized_similarity ==
  'kitten' vs 'sitting': distance=3  sim=0.5714
  'flaw' vs 'lawn': distance=2  sim=0.5000
  'abc' vs 'abc': distance=0  sim=1.0000
  '' vs 'abc': distance=3  sim=0.0000
== 自定义权重 weights=(插入, 删除, 替换) ==
  default=3  heavy_sub=5
PASS
```

## chinese-fuzzy-match

- 状态：`local`
- 命令：`.venv/bin/python examples/chinese_fuzzy_match.py`
- 退出码：0
- 完整输出：`reports/logs/chinese_fuzzy_match.log`

```text
== 错别字：北进市朝阳区 → 北京市朝阳区 ==
结果: ('北京市朝阳区', 83.33333333333334, 0)
== 部分查询：南山区 → 深圳市南山区（partial_ratio） ==
结果: ('深圳市南山区', 100.0, 3)
== 直接 fuzz.ratio：完全相同 = 100 ==
分数: 100.0
PASS
```

## dedupe-near-names

- 状态：`local`
- 命令：`.venv/bin/python examples/dedupe_near_names.py`
- 退出码：0
- 完整输出：`reports/logs/dedupe_near_names.log`

```text
== 两两 WRatio（调门槛依据） ==
  WRatio('张伟', '张伟') = 100.00
  WRatio('李娜', '李娜') = 100.00
  WRatio('Alice Smith', 'Alice Smth') = 95.24
== 原始（已 strip） ==
['张伟', '张伟', '李娜', '李娜', 'Alice Smith', 'Alice Smth', 'Bob Lee']
== threshold=85 去重后 ==
['张伟', '李娜', 'Alice Smith', 'Bob Lee']
PASS
```

## route-query-to-tools

- 状态：`local`
- 命令：`.venv/bin/python examples/route_query_to_tools.py`
- 退出码：0
- 完整输出：`reports/logs/route_query_to_tools.log`

```text
query='查一下文档里怎么配置'
  → tool='search_docs' score=100.00
query='run a select on users table'
  → tool='run_sql' score=100.00
query='帮我发封邮件提醒同事'
  → tool='send_email' score=100.00
query='开个支持工单'
  → tool='create_ticket' score=100.00
query='明天北京天气怎么样'
  → tool='get_weather' score=100.00
query='zzzz unrelated gibberish xyz'
  → tool=None score=0.00
PASS
```

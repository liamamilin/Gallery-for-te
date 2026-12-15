# VERIFY：warcio Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**
- 状态汇总：local=8, formal=0, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| extract-http-payload | local | 0 |
| filter-response-only | local | 0 |
| gzip-warc-roundtrip | local | 0 |
| iterate-warc-records | local | 0 |
| record-warc-headers | local | 0 |
| write-resource-record | local | 0 |
| write-warc-response | local | 0 |
| write-warcinfo | local | 0 |

## extract-http-payload

- 状态：`local`
- 命令：`python3 examples/extract_http_payload.py`
- 退出码：0
- 完整输出：`reports/logs/extract_http_payload.log`

```text
body=payload-ok status=200
PASS
```

## filter-response-only

- 状态：`local`
- 命令：`python3 examples/filter_response_only.py`
- 退出码：0
- 完整输出：`reports/logs/filter_response_only.log`

```text
n_response=1
PASS
```

## gzip-warc-roundtrip

- 状态：`local`
- 命令：`python3 examples/gzip_warc_roundtrip.py`
- 退出码：0
- 完整输出：`reports/logs/gzip_warc_roundtrip.log`

```text
body=gz-ok
PASS
```

## iterate-warc-records

- 状态：`local`
- 命令：`python3 examples/iterate_warc_records.py`
- 退出码：0
- 完整输出：`reports/logs/iterate_warc_records.log`

```text
http://example.com/a
types=['response']
PASS
```

## record-warc-headers

- 状态：`local`
- 命令：`python3 examples/record_warc_headers.py`
- 退出码：0
- 完整输出：`reports/logs/record_warc_headers.log`

```text
warc_type=response has_date=True
PASS
```

## write-resource-record

- 状态：`local`
- 命令：`python3 examples/write_resource_record.py`
- 退出码：0
- 完整输出：`reports/logs/write_resource_record.log`

```text
type=resource body=raw-bytes
PASS
```

## write-warc-response

- 状态：`local`
- 命令：`python3 examples/write_warc_response.py`
- 退出码：0
- 完整输出：`reports/logs/write_warc_response.log`

```text
has_warc=True
uri_ok=True
PASS
```

## write-warcinfo

- 状态：`local`
- 命令：`python3 examples/write_warcinfo.py`
- 退出码：0
- 完整输出：`reports/logs/write_warcinfo.log`

```text
type=warcinfo
PASS
```

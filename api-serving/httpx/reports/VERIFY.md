# VERIFY：httpx Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python 3.12.14 + httpx 0.28.1 / starlette 0.50.0 / python-multipart 0.0.20
- 运行方式：在 `httpx/` 目录执行 `python examples/<id_with_underscores>.py`
- 网络：案例本身不依赖外网（HTTPS 自签案例仅本机回环）

## 未覆盖说明

- 声明 python>=3.11，实测为 3.12.14。
- 前端 Vite 站点未在本次启动验证；已验证 `scripts/build_content.py`。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [async-client-get](#async-client-get) | basic | local | 0 |
| [auth-headers](#auth-headers) | basic | local | 0 |
| [mock-transport-testing](#mock-transport-testing) | standard | local | 0 |
| [multipart-upload](#multipart-upload) | standard | local | 0 |
| [retries-transport-pattern](#retries-transport-pattern) | standard | local | 0 |
| [streaming-response](#streaming-response) | standard | local | 0 |
| [sync-get-json](#sync-get-json) | basic | local | 0 |
| [sync-post-json](#sync-post-json) | basic | local | 0 |
| [timeout-config](#timeout-config) | standard | local | 0 |

## async-client-get

- 状态：`local`
- 命令：`python examples/async_client_get.py`
- 退出码：0
- 完整输出：`reports/logs/async_client_get.log`

```text
r1: 200 {'pong': True}
r2: 200 {'pong': True}
client closed after async with
```

## auth-headers

- 状态：`local`
- 命令：`python examples/auth_headers.py`
- 退出码：0
- 完整输出：`reports/logs/auth_headers.log`

```text
status: 200
echo  : {'authorization': 'Bearer tok_abc', 'x_request_id': 'req-1'}
```

## mock-transport-testing

- 状态：`local`
- 命令：`python examples/mock_transport_testing.py`
- 退出码：0
- 完整输出：`reports/logs/mock_transport_testing.log`

```text
get user : 200 {'id': 1, 'name': 'Ada'}
create   : 201 {'id': 2, 'created': True}
missing  : 404 {'detail': 'not found'}
```

## multipart-upload

- 状态：`local`
- 命令：`python examples/multipart_upload.py`
- 退出码：0
- 完整输出：`reports/logs/multipart_upload.log`

```text
status: 200
json  : {'filename': 'demo.bin', 'size': 20, 'preview': 'multipart-demo-b'}
```

## retries-transport-pattern

- 状态：`local`
- 命令：`python examples/retries_transport_pattern.py`
- 退出码：0
- 完整输出：`reports/logs/retries_transport_pattern.log`

```text
retry#1 status=503 sleep=0.010s
retry#2 status=503 sleep=0.020s
final status: 200 {'ok': True, 'n': 3}
server saw attempts: 3
```

## streaming-response

- 状态：`local`
- 命令：`python examples/streaming_response.py`
- 退出码：0
- 完整输出：`reports/logs/streaming_response.log`

```text
got chunk: b'chunk-A\nchunk-B\nchunk-C\n'
joined: chunk-A
chunk-B
chunk-C

chunks: 1
```

## sync-get-json

- 状态：`local`
- 命令：`python examples/sync_get_json.py`
- 退出码：0
- 完整输出：`reports/logs/sync_get_json.log`

```text
status: 200
json  : {'hello': 'httpx', 'path': '/api/hello'}
header content-type: application/json
```

## sync-post-json

- 状态：`local`
- 命令：`python examples/sync_post_json.py`
- 退出码：0
- 完整输出：`reports/logs/sync_post_json.log`

```text
status: 201
json  : {'id': 7, 'echo': {'name': 'pen', 'qty': 2}}
```

## timeout-config

- 状态：`local`
- 命令：`python examples/timeout_config.py`
- 退出码：0
- 完整输出：`reports/logs/timeout_config.log`

```text
fast: 200 {'ok': True}
timeout cfg: Timeout(connect=1.0, read=0.05, write=1.0, pool=1.0)
```


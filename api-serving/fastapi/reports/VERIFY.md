# VERIFY：fastapi Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python 3.12.14 + fastapi 0.128.0 / httpx 0.28.1 / pydantic 2.12.5（venv 内 uvicorn 0.56.0 为依赖）
- 运行方式：在 `fastapi/` 目录执行 `python examples/<id_with_underscores>.py`
- 网络：案例本身不依赖外网（HTTPS 自签案例仅本机回环）

## 未覆盖说明

- 声明 python>=3.11，实测为 3.12.14。
- 前端 Vite 站点未在本次启动验证；已验证 `scripts/build_content.py`。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [dependency-injection](#dependency-injection) | standard | local | 0 |
| [hello-get](#hello-get) | basic | local | 0 |
| [lifespan-startup](#lifespan-startup) | standard | local | 0 |
| [openapi-schema-access](#openapi-schema-access) | standard | local | 0 |
| [path-query-params](#path-query-params) | basic | local | 0 |
| [pydantic-request-body](#pydantic-request-body) | basic | local | 0 |
| [streaming-sse-response](#streaming-sse-response) | standard | local | 0 |
| [testclient-assertions](#testclient-assertions) | standard | local | 0 |
| [upload-file](#upload-file) | standard | local | 0 |

## dependency-injection

- 状态：`local`
- 命令：`python examples/dependency_injection.py`
- 退出码：0
- 完整输出：`reports/logs/dependency_injection.log`

```text
无 token : 401 {'detail': 'invalid token'}
有 token : 200 {'user': 'ada', 'token_prefix': 'secret'}
admin   : 200 {'role': 'admin', 'ok': 'true'}
```

## hello-get

- 状态：`local`
- 命令：`python examples/hello_get.py`
- 退出码：0
- 完整输出：`reports/logs/hello_get.log`

```text
GET /      : 200 {'message': 'hello, fastapi'}
GET /health: 200 {'status': 'ok'}
```

## lifespan-startup

- 状态：`local`
- 命令：`python examples/lifespan_startup.py`
- 退出码：0
- 完整输出：`reports/logs/lifespan_startup.log`

```text
startup: db ready
第1次: {'ready': True, 'hits': 1}
第2次: {'ready': True, 'hits': 2}
shutdown: db closed, hits= 2
```

## openapi-schema-access

- 状态：`local`
- 命令：`python examples/openapi_schema_access.py`
- 退出码：0
- 完整输出：`reports/logs/openapi_schema_access.log`

```text
openapi: 3.1...
title  : OpenAPI Demo 0.1.0
paths  : ['/echo']
summary: 回显文本
tag    : ['demo']
app.openapi paths: ['/echo']
```

## path-query-params

- 状态：`local`
- 命令：`python examples/path_query_params.py`
- 退出码：0
- 完整输出：`reports/logs/path_query_params.log`

```text
合法请求: 200 {'item_id': 42, 'q': 'notebook', 'limit': 3}
limit=0 : 422 greater_than_equal
```

## pydantic-request-body

- 状态：`local`
- 命令：`python examples/pydantic_request_body.py`
- 退出码：0
- 完整输出：`reports/logs/pydantic_request_body.log`

```text
创建成功: 201 {'name': 'mug', 'price': 12.5, 'tags': ['kitchen'], 'id': 1001}
价格非法: 422 ['body', 'price']
```

## streaming-sse-response

- 状态：`local`
- 命令：`python examples/streaming_sse_response.py`
- 退出码：0
- 完整输出：`reports/logs/streaming_sse_response.log`

```text
status: 200
media : text/event-stream
--- SSE body ---
event: tick
data: {"seq": 0, "text": "tick-0"}

event: tick
data: {"seq": 1, "text": "tick-1"}

event: tick
data: {"seq": 2, "text": "tick-2"}

event: done
data: {"ok": true}

事件数: 4
```

## testclient-assertions

- 状态：`local`
- 命令：`python examples/testclient_assertions.py`
- 退出码：0
- 完整输出：`reports/logs/testclient_assertions.log`

```text
assertions: all passed
final     : {'count': 5, 'required': 5}
```

## upload-file

- 状态：`local`
- 命令：`python examples/upload_file.py`
- 退出码：0
- 完整输出：`reports/logs/upload_file.log`

```text
上传结果: 200 {'filename': 'note.txt', 'content_type': 'text/plain', 'size': 18, 'preview': 'hello upload\nline2'}
```


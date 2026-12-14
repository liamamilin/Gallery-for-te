# VERIFY：uvicorn Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python 3.12.14 + uvicorn 0.40.0 / starlette 0.50.0 / httpx 0.28.1；HTTPS 案例需本机 openssl
- 运行方式：在 `uvicorn/` 目录执行 `python examples/<id_with_underscores>.py`
- 网络：案例本身不依赖外网（HTTPS 自签案例仅本机回环）

## 未覆盖说明

- 声明 python>=3.11，实测为 3.12.14。
- 前端 Vite 站点未在本次启动验证；已验证 `scripts/build_content.py`。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [custom-logging-config](#custom-logging-config) | standard | local | 0 |
| [factory-app-string](#factory-app-string) | standard | local | 0 |
| [graceful-shutdown-pattern](#graceful-shutdown-pattern) | standard | local | 0 |
| [https-ssl-self-signed-note](#https-ssl-self-signed-note) | advanced | local | 0 |
| [lifespan-with-asgi](#lifespan-with-asgi) | standard | local | 0 |
| [reload-dev-note](#reload-dev-note) | basic | local | 0 |
| [run-asgi-programmatic](#run-asgi-programmatic) | basic | local | 0 |
| [workers-multiprocess-note](#workers-multiprocess-note) | basic | local | 0 |

## custom-logging-config

- 状态：`local`
- 命令：`python examples/custom_logging_config.py`
- 退出码：0
- 完整输出：`reports/logs/custom_logging_config.log`

```text
INFO uvicorn.error :: Started server process [35148]
INFO uvicorn.error :: Waiting for application startup.
INFO uvicorn.error :: Application startup complete.
INFO uvicorn.error :: Uvicorn running on http://127.0.0.1:54758 (Press CTRL+C to quit)
INFO gallery :: custom logger works on port 54758
INFO uvicorn.access :: 127.0.0.1:54761 - "GET / HTTP/1.1" 200
INFO uvicorn.error :: Shutting down
INFO uvicorn.error :: Waiting for application shutdown.
INFO uvicorn.error :: Application shutdown complete.
INFO uvicorn.error :: Finished server process [35148]
response: 200 logged
log_config keys: ['gallery', 'uvicorn', 'uvicorn.access', 'uvicorn.error']
```

## factory-app-string

- 状态：`local`
- 命令：`python examples/factory_app_string.py`
- 退出码：0
- 完整输出：`reports/logs/factory_app_string.log`

```text
factory flag: True
app target  : <function create_app at 0x105b0a7a0>
response    : 200 {'factory': True, 'name': 'create_app'}
CLI 等价    : uvicorn path.to.module:create_app --factory
```

## graceful-shutdown-pattern

- 状态：`local`
- 命令：`python examples/graceful_shutdown_pattern.py`
- 退出码：0
- 完整输出：`reports/logs/graceful_shutdown_pattern.log`

```text
signal should_exit while request in flight
finished requests: 1
thread alive    : False
pattern: 生产环境用 SIGTERM；库内短跑用 server.should_exit=True
```

## https-ssl-self-signed-note

- 状态：`local`
- 命令：`python examples/https_ssl_self_signed_note.py`
- 退出码：0
- 完整输出：`reports/logs/https_ssl_self_signed_note.log`

```text
ssl_keyfile : key.pem
ssl_certfile: cert.pem
https status: 200 {'tls': True}
note: 自签仅适合本地/实验；浏览器与默认 httpx 都会报警。
```

## lifespan-with-asgi

- 状态：`local`
- 命令：`python examples/lifespan_with_asgi.py`
- 退出码：0
- 完整输出：`reports/logs/lifespan_with_asgi.log`

```text
during : {'marker': 'ready', 'events': ['startup']}
events : ['startup', 'shutdown']
```

## reload-dev-note

- 状态：`local`
- 命令：`python examples/reload_dev_note.py`
- 退出码：0
- 完整输出：`reports/logs/reload_dev_note.log`

```text
WARNING:  Current configuration will not reload as not all conditions are met, please refer to documentation.
reload      : True
reload_dirs : []
说明: Config(reload=True) 主要给 CLI/uvicorn.run 的监督进程使用。
直接 Server(config).run() 时不要依赖 reload（不会监视文件）。
开发推荐: uvicorn module:app --reload --port 8000
```

## run-asgi-programmatic

- 状态：`local`
- 命令：`python examples/run_asgi_programmatic.py`
- 退出码：0
- 完整输出：`reports/logs/run_asgi_programmatic.log`

```text
port   : 54775
status : 200 {'served_by': 'uvicorn', 'ok': True}
stopped: True
```

## workers-multiprocess-note

- 状态：`local`
- 命令：`python examples/workers_multiprocess_note.py`
- 退出码：0
- 完整输出：`reports/logs/workers_multiprocess_note.log`

```text
workers=1 -> 1
workers=4 -> 4
说明: uvicorn.Server(config).run() 始终在当前进程跑 1 个 worker。
多进程请用 CLI: uvicorn module:app --workers 4
或: uvicorn.run('module:app', workers=4) 由父进程再拉起子进程。
```


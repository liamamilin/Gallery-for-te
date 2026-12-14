# TASKS：用户想用 Uvicorn 完成的事

## 启动应用
- ✅ Config + Server 编程式短跑 → `run-asgi-programmatic`
- ✅ factory=True 延迟创建 → `factory-app-string`
- ⬜ 从导入字符串 `module:app` 启动（需独立模块文件）

## 多进程与热重载
- ✅ workers 边界说明 → `workers-multiprocess-note`
- ✅ reload 开发说明 → `reload-dev-note`
- ⬜ 真实多 worker 压测（超出本库短跑范围）

## 生命周期与关闭
- ✅ lifespan 事件 → `lifespan-with-asgi`
- ✅ should_exit 优雅停机 → `graceful-shutdown-pattern`

## 日志与 TLS
- ✅ 自定义 logging dictConfig → `custom-logging-config`
- ✅ 自签证书 HTTPS 短跑 → `https-ssl-self-signed-note`
- ⬜ 反向代理头 / proxy_headers 细节

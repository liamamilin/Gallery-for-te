# TASKS：用户想用 HTTPX 完成的事

## 同步调用
- ✅ GET JSON → `sync-get-json`
- ✅ POST JSON → `sync-post-json`
- ⬜ PUT/PATCH/DELETE；跟随重定向控制

## 异步客户端
- ✅ AsyncClient → `async-client-get`
- ⬜ 并发 gather；流式异步 iter

## 超时与重试
- ✅ Timeout / ReadTimeout → `timeout-config`
- ✅ 应用层退避重试 → `retries-transport-pattern`
- ⬜ 代理 / HTTP/2 开关

## 流式与上传
- ✅ iter_bytes 流式 → `streaming-response`
- ✅ multipart 上传 → `multipart-upload`

## 认证与测试
- ✅ Authorization 头 → `auth-headers`
- ✅ MockTransport → `mock-transport-testing`
- ⬜ Cookies / 自定义 Auth 类

# TASKS：用户想用 FastAPI 完成的事

按「用户想完成的事」分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

## 定义路由与参数
- ✅ 最小 GET JSON → `hello-get`
- ✅ 路径 + 查询参数与校验 → `path-query-params`
- ⬜ Cookie / Header 参数模型化
- ⬜ APIRouter 分包与前缀

## 接收与校验请求体
- ✅ Pydantic body + response_model → `pydantic-request-body`
- ✅ UploadFile multipart → `upload-file`
- ⬜ Form 表单字段；多文件列表

## 依赖注入与生命周期
- ✅ Depends 共享鉴权 → `dependency-injection`
- ✅ lifespan startup/shutdown → `lifespan-startup`
- ⬜ 带 yield 的依赖（请求级资源）
- ⬜ 中间件与 CORS

## 流式与文档
- ✅ SSE StreamingResponse → `streaming-sse-response`
- ✅ OpenAPI schema 访问 → `openapi-schema-access`
- ⬜ WebSocket；后台任务 BackgroundTasks

## 测试验收
- ✅ TestClient 断言脚本 → `testclient-assertions`
- ⬜ pytest fixture 体系；覆盖率

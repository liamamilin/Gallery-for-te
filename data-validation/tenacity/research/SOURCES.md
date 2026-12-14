# SOURCES：信息来源

调研日期：2026-12-14。案例代码由本机实跑验证，不直接复制文档示例。

| key | 来源 | 用途 |
|---|---|---|
| tenacity-docs | https://tenacity.readthedocs.io/en/latest/ | 用法：stop / wait / retry / reraise / 回调 / 异步 / 代码块 |
| tenacity-api | https://tenacity.readthedocs.io/en/latest/api.html | API：Retrying、AsyncRetrying、stop_*、wait_*、retry_* |
| tenacity-changelog | https://tenacity.readthedocs.io/en/latest/changelog.html | 变更说明（RTD 页停留在较旧版本） |
| tenacity-github | https://github.com/jd/tenacity | 源码与 issue；9.x 行为以包源码为准 |
| tenacity-pypi | https://pypi.org/project/tenacity/ | 版本：本库锁定 9.2.1（Python >=3.10） |
| aws-jitter | https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/ | 指数退避 + jitter 动机 |
| mdn-retry-after | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After | HTTP Retry-After 语义 |
| mdn-429 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Status/429 | 429 Too Many Requests |

## 版本注意

- RTD「latest」文档页修订较旧；`wait_exception` 等 API 以已安装的 `tenacity==9.2.1` 源码为准。
- 本库全部案例在 Python 3.10.13 + tenacity 9.2.1 上实跑通过。

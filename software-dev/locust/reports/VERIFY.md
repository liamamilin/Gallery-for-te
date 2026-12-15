# VERIFY：locust Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- Python：3.10.13
- 依赖：locust 2.46.0（pip install -r requirements.txt）
- 网络：案例使用进程内 http.server，不访问外网
- 批量：`python3 scripts/verify_examples.py` → **8/8 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| catch-response-mark-fail | local | 0 |
| constant-wait-time | local | 0 |
| environment-local-runner | local | 0 |
| httpuser-get-ok | local | 0 |
| httpuser-post-json | local | 0 |
| load-shape-stages | local | 0 |
| sequential-taskset-flow | local | 0 |
| task-tag-filter | local | 0 |

## 说明

各案例完整 stdout 见 `reports/logs/*.log`。gevent 退出时可能有 stderr 噪音，不影响 PASS。

## catch-response-mark-fail

- 状态：`local`
- 命令：`python3 examples/catch_response_mark_fail.py`
- 退出码：0
- 完整输出：`reports/logs/catch_response_mark_fail.log`

```text
requests=2591 failures=2591
PASS
```

## constant-wait-time

- 状态：`local`
- 命令：`python3 examples/constant_wait_time.py`
- 退出码：0
- 完整输出：`reports/logs/constant_wait_time.log`

```text
count=4 stamps=[3083481.349, 3083481.793, 3083482.349, 3083482.897]
gaps=[0.444, 0.556, 0.548]
PASS
```

## environment-local-runner

- 状态：`local`
- 命令：`python3 examples/environment_local_runner.py`
- 退出码：0
- 完整输出：`reports/logs/environment_local_runner.log`

```text
users_started=3 requests=1818 failures=0 rps=1790.8
PASS
```

## httpuser-get-ok

- 状态：`local`
- 命令：`python3 examples/httpuser_get_ok.py`
- 退出码：0
- 完整输出：`reports/logs/httpuser_get_ok.log`

```text
host=http://127.0.0.1:57971 requests=3477 failures=0
PASS
```

## httpuser-post-json

- 状态：`local`
- 命令：`python3 examples/httpuser_post_json.py`
- 退出码：0
- 完整输出：`reports/logs/httpuser_post_json.log`

```text
payload={"q": "负载", "n": 3}
requests=3184 failures=0
PASS
```

## load-shape-stages

- 状态：`local`
- 命令：`python3 examples/load_shape_stages.py`
- 退出码：0
- 完整输出：`reports/logs/load_shape_stages.log`

```text
requests=26 final_users=0
PASS
```

## sequential-taskset-flow

- 状态：`local`
- 命令：`python3 examples/sequential_taskset_flow.py`
- 退出码：0
- 完整输出：`reports/logs/sequential_taskset_flow.log`

```text
'/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login', '/order', '/logout', '/login']
PASS
```

## task-tag-filter

- 状态：`local`
- 命令：`python3 examples/task_tag_filter.py`
- 退出码：0
- 完整输出：`reports/logs/task_tag_filter.log`

```text
hits={'/read': 3369}
PASS
```


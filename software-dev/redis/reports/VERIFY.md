# VERIFY：redis Gallery 案例验证记录

## 环境

- 日期：2026-12-15
- 验证模式：**formal-only**（形式验证）
- 原因：案例依赖 Redis Server；本馆按 HEAVY formal-only 不启 redis-server、不端到端实跑。
- 证据：`python3 scripts/verify_examples.py` → 对 `examples/*.py` 执行 `py_compile` 语法检查
- **未实跑**案例脚本；不得将本记录解读为 local

## 汇总

| 案例 | verification | 语法检查 |
|---|---|---|
| strict-get-set | formal | py_compile |
| hash-hset-hgetall | formal | py_compile |
| list-lpush-lrange | formal | py_compile |
| set-sadd-smembers | formal | py_compile |
| sorted-set-zadd-zrange | formal | py_compile |
| pipeline-multi-set | formal | py_compile |
| pubsub-publish-subscribe | formal | py_compile |
| expire-ttl | formal | py_compile |
| scan-iter-keys | formal | py_compile |

## 说明

可选说明：可用 fakeredis 做本地对照，但本馆目标仍为 redis-py + 真实 Redis API。

详见 `reports/verify_run.json`。

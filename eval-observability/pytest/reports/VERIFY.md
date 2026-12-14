# VERIFY：Pytest Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（独立 venv `.venv`）
- pytest：9.2.0
- pytest-asyncio：1.5.0
- 网络：案例运行本身不访问外网
- 机器汇总：`reports/verify_run.json` → **12/12 passed**

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| [approx-embedding-score](#approx-embedding-score) | local | 0 |
| [asyncio-mock-llm](#asyncio-mock-llm) | mock | 0 |
| [basic-first-test](#basic-first-test) | local | 0 |
| [caplog-capture-logger](#caplog-capture-logger) | local | 0 |
| [fixture-factory-client](#fixture-factory-client) | local | 0 |
| [fixture-share-setup](#fixture-share-setup) | local | 0 |
| [fixture-yield-teardown](#fixture-yield-teardown) | local | 0 |
| [marks-skip-xfail-custom](#marks-skip-xfail-custom) | local | 0 |
| [monkeypatch-env-client](#monkeypatch-env-client) | local | 0 |
| [parametrize-llm-prompts](#parametrize-llm-prompts) | local | 0 |
| [parametrize-with-ids](#parametrize-with-ids) | local | 0 |
| [tmp-path-golden-json](#tmp-path-golden-json) | local | 0 |

## 明细

## approx-embedding-score

- 状态：`local`
- 命令：`.venv/bin/python examples/approx_embedding_score.py`
- 退出码：0
- 完整输出：`reports/logs/approx_embedding_score.log`

```text
== approx：embedding 相似度 ==
.                                                                        [100%]
1 passed in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：浮点相似度用 approx(abs=/rel=) 断言，避免 == 直接比较失败。
PASS
```

## asyncio-mock-llm

- 状态：`mock`
- 命令：`.venv/bin/python examples/asyncio_mock_llm.py`
- 退出码：0
- 完整输出：`reports/logs/asyncio_mock_llm.log`

```text
== pytest-asyncio + mock LLM ==
..                                                                       [100%]
2 passed in 0.01s
摘要：asyncio_mode=auto + async def 测试；FakeLLM 无外网，贴近 Agent 异步调用形态。
PASS
```

## basic-first-test

- 状态：`local`
- 命令：`.venv/bin/python examples/basic_first_test.py`
- 退出码：0
- 完整输出：`reports/logs/basic_first_test.log`

```text
== 临时测试目录 ==
/var/folders/hr/tz7sdpwx2xv30x2xydhkg70w0000gn/T/pytest-gallery-basic-j1vs99ts
== 运行：python -m pytest -q ==
..                                                                       [100%]
2 passed in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：收集到 2 个测试，全部通过；这是最小可运行的 pytest 闭环。
PASS
```

## caplog-capture-logger

- 状态：`local`
- 命令：`.venv/bin/python examples/caplog_capture_logger.py`
- 退出码：0
- 完整输出：`reports/logs/caplog_capture_logger.log`

```text
== caplog 捕获 logger ==
.                                                                        [100%]
1 passed in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：caplog.at_level + caplog.text/records 可断言应用侧可观测日志，无需看 stderr。
PASS
```

## fixture-factory-client

- 状态：`local`
- 命令：`.venv/bin/python examples/fixture_factory_client.py`
- 退出码：0
- 完整输出：`reports/logs/fixture_factory_client.log`

```text
== 工厂 fixture：按需造客户端 ==
.                                                                        [100%]
1 passed in 0.00s
摘要：fixture 返回工厂函数，同一用例内可创建多个不同配置的客户端。
PASS

--- stderr ---
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

## fixture-share-setup

- 状态：`local`
- 命令：`.venv/bin/python examples/fixture_share_setup.py`
- 退出码：0
- 完整输出：`reports/logs/fixture_share_setup.log`

```text
== fixture 共享 FakeLLM ==
..                                                                       [100%]
2 passed in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：两个测试各自拿到独立的 FakeLLM 实例（默认 function 作用域），无需在每个测试里手写 setup。
PASS
```

## fixture-yield-teardown

- 状态：`local`
- 命令：`.venv/bin/python examples/fixture_yield_teardown.py`
- 退出码：0
- 完整输出：`reports/logs/fixture_yield_teardown.log`

```text
== yield fixture：opened → 测试 → closed ==
..                                                                       [100%]
2 passed in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：yield 前是 setup，yield 后是 teardown；第二个测试确认上一用例已执行 close。
PASS
```

## marks-skip-xfail-custom

- 状态：`local`
- 命令：`.venv/bin/python examples/marks_skip_xfail_custom.py`
- 退出码：0
- 完整输出：`reports/logs/marks_skip_xfail_custom.log`

```text
== 全量收集（含 skip / xfail）==
.sx.                                                                     [100%]
2 passed, 1 skipped, 1 xfailed in 0.02s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
== 仅 -m llm ==
.                                                                        [100%]
1 passed, 3 deselected in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：skip 不计失败；xfail 失败记为预期失败；自定义 mark + -m 可只跑 LLM 子集。
PASS
```

## monkeypatch-env-client

- 状态：`local`
- 命令：`.venv/bin/python examples/monkeypatch_env_client.py`
- 退出码：0
- 完整输出：`reports/logs/monkeypatch_env_client.log`

```text
== monkeypatch：环境变量 + 客户端 ==
.                                                                        [100%]
1 passed in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：setenv 提供假 Key，setattr 替换 get_client；测试不触网、用例结束自动还原。
PASS
```

## parametrize-llm-prompts

- 状态：`local`
- 命令：`.venv/bin/python examples/parametrize_llm_prompts.py`
- 退出码：0
- 完整输出：`reports/logs/parametrize_llm_prompts.log`

```text
== parametrize：3 组 prompt ==
...                                                                      [100%]
3 passed in 0.01s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：一组测试函数展开为 3 条用例，适合评测多 prompt 回归。
PASS
```

## parametrize-with-ids

- 状态：`local`
- 命令：`.venv/bin/python examples/parametrize_with_ids.py`
- 退出码：0
- 完整输出：`reports/logs/parametrize_with_ids.log`

```text
rootdir: /var/folders/hr/tz7sdpwx2xv30x2xydhkg70w0000gn/T/pytest-gallery-ids-fw1i2gkm
plugins: asyncio-1.5.0
asyncio: mode=strict, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collecting ... collected 3 items

<Dir pytest-gallery-ids-fw1i2gkm>
  <Module test_ids.py>
    <Function test_nonempty_prompt[zh-hello]>
    <Function test_nonempty_prompt[en-hello]>
    <Function test_nonempty_prompt[empty]>

========================== 3 tests collected in 0.08s ==========================
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
== 实跑 ==
...                                                                      [100%]
3 passed in 0.00s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：ids 出现在收集/失败节点名中，评测表用业务名比 [0]/[1] 更好读。
PASS
```

## tmp-path-golden-json

- 状态：`local`
- 命令：`.venv/bin/python examples/tmp_path_golden_json.py`
- 退出码：0
- 完整输出：`reports/logs/tmp_path_golden_json.log`

```text
== tmp_path 黄金 JSON ==
.                                                                        [100%]
1 passed in 0.19s
/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy/eval-observability/pytest/.venv/lib/python3.10/site-packages/pytest_asyncio/plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
摘要：用例内用 tmp_path 写黄金文件并 roundtrip；隔离、可复现、无污染仓库。
PASS
```


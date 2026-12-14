# VERIFY：JSON Schema Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13（独立 venv `.venv`）
- jsonschema：4.26.0
- 网络：案例运行本身不访问外网；LLM 案例为本地 Fake 工具参数
- 运行方式：`.venv/bin/python examples/<id_with_underscores>.py`；批量：`.venv/bin/python scripts/verify_examples.py`
- 机器汇总：`reports/verify_run.json` → **10/10 passed**

## 未覆盖说明

- 未测 Python 3.11+；案例未使用 3.10 以外的语法。
- 前端站点（Vite）未在本轮逐页点检，仅确认 `scripts/build_content.py` 写出 bundle（10 cases, local=10）。
- 未覆盖跨文件/远程 `$ref`、`ErrorTree`、真实 LLM API。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [validate-dict-basic](#validate-dict-basic) | basic | local | 0 |
| [draft-validator-class](#draft-validator-class) | basic | local | 0 |
| [format-checker-email](#format-checker-email) | basic | local | 0 |
| [custom-format-checker](#custom-format-checker) | standard | local | 0 |
| [iter-all-errors](#iter-all-errors) | basic | local | 0 |
| [error-path-details](#error-path-details) | standard | local | 0 |
| [check-schema-itself](#check-schema-itself) | basic | local | 0 |
| [ref-local-definitions](#ref-local-definitions) | standard | local | 0 |
| [common-validation-failures](#common-validation-failures) | basic | local | 0 |
| [llm-tool-args-validate](#llm-tool-args-validate) | standard | local | 0 |

## validate-dict-basic

- 状态：`local`
- 命令：`.venv/bin/python examples/validate_dict_basic.py`
- 退出码：0
- 完整输出：`reports/logs/validate_dict_basic.log`

```text
== 合法实例 ==
通过: {'name': '张三', 'age': 30}
== 缺少必填字段 ==
捕获 ValidationError: 'age' is a required property
== 类型错误 ==
捕获 ValidationError: '三十' is not of type 'integer'
PASS
```

## draft-validator-class

- 状态：`local`
- 命令：`.venv/bin/python examples/draft_validator_class.py`
- 退出码：0
- 完整输出：`reports/logs/draft_validator_class.log`

```text
Validator 类: Draft202012Validator
== is_valid ==
合法: True 非法: False
== validate 抛错 ==
异常类型: ValidationError | 120 is greater than the maximum of 100
== 同一 Validator 复用 ==
批量结果: [True, True, True]
PASS
```

## format-checker-email

- 状态：`local`
- 命令：`.venv/bin/python examples/format_checker_email.py`
- 退出码：0
- 完整输出：`reports/logs/format_checker_email.log`

```text
== 无 FormatChecker：畸形 email 也会通过 ==
bare.is_valid(not-an-email) = True
== 有 FormatChecker：拒绝畸形 email ==
捕获: 'not-an-email' is not a 'email'
== 合法 email ==
通过: {'email': 'user@example.com'}
PASS
```

## custom-format-checker

- 状态：`local`
- 命令：`.venv/bin/python examples/custom_format_checker.py`
- 退出码：0
- 完整输出：`reports/logs/custom_format_checker.log`

```text
== 合法 phone ==
通过: {'phone': '+8613800138000'}
== 非法 phone ==
捕获: 'abc-123' is not a 'phone'
== 位数过短 ==
捕获: '12345' is not a 'phone'
PASS
```

## iter-all-errors

- 状态：`local`
- 命令：`.venv/bin/python examples/iter_all_errors.py`
- 退出码：0
- 完整输出：`reports/logs/iter_all_errors.log`

```text
共 4 个错误：
  [(root)] additionalProperties: Additional properties are not allowed ('extra' was unexpected)
  [age] minimum: -1 is less than the minimum of 0
  [email] minLength: 'x' is too short
  [name] minLength: '' should be non-empty
涉及关键字: ['additionalProperties', 'minLength', 'minimum']
PASS
```

## error-path-details

- 状态：`local`
- 命令：`.venv/bin/python examples/error_path_details.py`
- 退出码：0
- 完整输出：`reports/logs/error_path_details.log`

```text
== 嵌套字段越界 ==
message: 200 is greater than the maximum of 150
absolute_path: ['user', 'profile', 'age']
absolute_schema_path: ['properties', 'user', 'properties', 'profile', 'properties', 'age', 'maximum']
validator: maximum
validator_value: 150
instance 片段: 200
PASS
```

## check-schema-itself

- 状态：`local`
- 命令：`.venv/bin/python examples/check_schema_itself.py`
- 退出码：0
- 完整输出：`reports/logs/check_schema_itself.log`

```text
== 合法 Schema ==
check_schema 通过
实例校验通过: {'n': 3}
== 非法 Schema ==
捕获 SchemaError: 'not-a-real-type' is not valid under any of the given schemas
PASS
```

## ref-local-definitions

- 状态：`local`
- 命令：`.venv/bin/python examples/ref_local_definitions.py`
- 退出码：0
- 完整输出：`reports/logs/ref_local_definitions.log`

```text
== 合法 Person ==
通过: 张三 上海
== home.zip 不符合 pattern ==
路径: ['home', 'zip'] | 'ABC' does not match '^[0-9]{5,6}$'
PASS
```

## common-validation-failures

- 状态：`local`
- 命令：`.venv/bin/python examples/common_validation_failures.py`
- 退出码：0
- 完整输出：`reports/logs/common_validation_failures.log`

```text
== 五种常见失败 ==
  required               -> required: 'role' is a required property
  type                   -> type: '高' is not of type 'integer'
  enum                   -> enum: 'root' is not one of ['admin', 'user', 'guest']
  minimum                -> minimum: 0 is less than the minimum of 1
  additionalProperties   -> additionalProperties: Additional properties are not allowed ('hack' was unexpected)
PASS
```

## llm-tool-args-validate

- 状态：`local`（Fake 工具参数，未调真实模型）
- 命令：`.venv/bin/python examples/llm_tool_args_validate.py`
- 退出码：0
- 完整输出：`reports/logs/llm_tool_args_validate.log`

```text
== 第 1 次：缺必填 + 额外字段 ==
arguments: {'top_k': 3, 'unknown': True}
错误关键字: ['additionalProperties', 'required']
== 第 2 次：top_k 越界 / since 非 date ==
arguments: {'query': 'jsonschema FormatChecker', 'top_k': 99, 'filters': {'since': '昨天'}}
路径: ['top_k', 'filters.since']
关键字: ['format', 'maximum']
== 第 3 次：合格，可交给本地工具执行 ==
可执行 arguments: {'query': 'jsonschema FormatChecker', 'top_k': 5, 'filters': {'lang': 'zh', 'since': '2026-12-01'}}
PASS
```

## build_content.py

```text
wrote .../site/public/content/bundle.json (10 cases, local=10)
```

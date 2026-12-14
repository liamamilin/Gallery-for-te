# SOURCES：信息来源

调研日期：2026-12-14。案例代码由本机实跑验证，不直接复制文档示例。

| key | 来源 | 用途 |
|---|---|---|
| jsonschema-docs | https://python-jsonschema.readthedocs.io/en/stable/ | 总览与安装 |
| jsonschema-validate | https://python-jsonschema.readthedocs.io/en/stable/validate/ | validate / Validator / check_schema / FormatChecker |
| jsonschema-errors | https://python-jsonschema.readthedocs.io/en/stable/errors/ | ValidationError 字段、iter_errors、ErrorTree |
| jsonschema-format | https://python-jsonschema.readthedocs.io/en/stable/validate/#jsonschema.FormatChecker | format 默认不强制；自定义 checks |
| jsonschema-github | https://github.com/python-jsonschema/jsonschema | 源码与 issue |
| jsonschema-pypi | https://pypi.org/project/jsonschema/ | 版本：本库锁定 4.26.0 |
| json-schema-org | https://json-schema.org/ | 规范语义：$ref、$defs、format 注解性 |

## 版本注意

- 本库全部案例在 Python 3.10 + jsonschema 4.26.0 上实跑通过。
- Draft 2020-12 使用 `$defs`；旧稿 `definitions` 仍常见于存量 Schema。
- `format` 须显式传入 `FormatChecker()` 才会生效。

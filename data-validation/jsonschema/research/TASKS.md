# TASKS：用户想用 jsonschema 完成的事

按「用户想完成的事」分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

SCOPE：python-jsonschema 的实例校验、FormatChecker、错误报告、check_schema、文档内 `$ref`；LLM 场景用本地 Fake 工具参数，不依赖外网与真实模型 API。

## 校验数据是否符合 Schema
- ✅ 基础 `validate()`：合法 / required / type → `validate-dict-basic`
- ✅ 显式 `Draft202012Validator` + `is_valid` 复用 → `draft-validator-class`
- ✅ `iter_errors` 收集全部错误 → `iter-all-errors`
- ✅ 嵌套 `absolute_path` / `validator_value` → `error-path-details`
- ⬜ `ErrorTree` 结构化错误树的独立入口
- ⬜ `best_match` 在 oneOf 下挑选「最可能」错误

## 格式检查与 $ref
- ✅ 内置 `FormatChecker` + `email`（默认不强制）→ `format-checker-email`
- ✅ `@checker.checks` 自定义 `phone` → `custom-format-checker`
- ✅ 文档内 `$defs` + `$ref` → `ref-local-definitions`
- ⬜ 跨文件 / 远程 `$ref`（需 retrieval URI）
- ⬜ `uri` / `ipv6` 等其他内置 format 的独立最小案例

## 校验 Schema 本身与常见失败
- ✅ `check_schema` / `SchemaError` → `check-schema-itself`
- ✅ required / type / enum / minimum / additionalProperties → `common-validation-failures`
- ⬜ `unevaluatedProperties`、依赖关键字等进阶约束的独立案例

## LLM / 工具参数场景
- ✅ 本地 Fake 三轮 tool arguments 校验 → `llm-tool-args-validate`
- ⬜ 真实 OpenAI/Anthropic tools 端到端（需 Key，本轮不做）

## 通用操作
- ⬜ 独立「只讲 Validator 缓存 / 多线程复用」案例（能力已含在 draft-validator-class）
- ⬜ `TypeChecker` 扩展 Python 类型映射

## 覆盖结论

核心操作空间（validate、Draft Validator、FormatChecker、自定义 format、iter_errors、错误路径、check_schema、本地 $ref、常见失败、LLM 工具参数）已有独立可运行案例。剩余缺口多为跨文档引用、ErrorTree 细节或需外部凭据的端到端场景。

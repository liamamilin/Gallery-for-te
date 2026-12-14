# TASKS：用户想用 pydantic 完成的事

按"用户想完成的事"分组；状态：✅ 已建案例，⬜ 未覆盖（见缺口）。

## 定义模型并解析数据
- ✅ 定义模型并解析 dict / JSON → `basic-model-parse-dict-json`
- ✅ 不定义模型校验 list/dict/TypedDict/dataclass → `type-adapter-no-model`
- ✅ 嵌套结构解析与深层错误定位 → `nested-models-order`
- ✅ 泛型响应结构 → `generic-api-response`

## 约束与自定义校验
- ✅ 数值/长度/正则约束 → `field-constraints-ge-le-pattern`
- ✅ 字段级清洗与校验 → `field-validator-normalize`
- ✅ 跨字段校验 → `model-validator-cross-field`
- ✅ 错误转 API 响应 → `validation-error-handling`
- ⬜ Annotated + AfterValidator/BeforeValidator 可复用校验器
- ⬜ EmailStr / HttpUrl / SecretStr 等内置特殊类型（EmailStr 需 email-validator）
- ⬜ validate_call 校验函数参数

## 多形态数据分派
- ✅ discriminated union → `discriminated-union-events`
- ⬜ callable Discriminator + Tag；smart-mode 普通 Union 行为

## 输出与 Schema
- ✅ model_dump / model_dump_json 开关 → `model-dump-serialization`
- ✅ computed_field、field_serializer、alias_generator → `computed-field-serializer`
- ✅ 导出 JSON Schema → `json-schema-generation`
- ⬜ 从 JSON Schema 反向生成模型（需第三方 datamodel-code-generator）
- ⬜ model_serializer 自定义整体输出

## 行为配置与环境
- ✅ ConfigDict：forbid / strict / frozen / validate_assignment → `config-dict-strict-forbid`
- ✅ pydantic-settings 环境变量配置 → `settings-from-env`
- ⬜ 与 FastAPI / SQLModel / LLM 结构化输出的集成
- ⬜ dataclass、pydantic.dataclasses；model_rebuild 与前向引用

# VERIFY：Pydantic Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.12.14（Homebrew，独立 venv `/tmp/pydvenv`）
- pydantic 2.14.4（pydantic-core 2.50.5）；pydantic-settings 2.16.4
- 网络：仅用于 pip 安装与文档链接 HTTP 200 检查；案例运行本身不联网、不需要 API Key
- 运行方式：`python examples/<id_with_underscores>.py`，在 `pydantic/` 目录下执行

## 未覆盖说明

- 案例声明 `python >=3.11`，但仅在 3.12.14 上实际运行；尝试创建 3.11 venv 失败（本机 uv 管理的 3.11 解释器损坏），因此 3.11 **未验证**。案例均未使用 3.12 专有语法。
- 前端站点（`site/`，Vite）未在本次任务中启动验证，仅验证 `scripts/build_content.py` 成功。

## 汇总

| 案例 | 级别 | verification | 退出码 |
|---|---|---|---|
| [basic-model-parse-dict-json](#basic-model-parse-dict-json) | basic | local | 0 |
| [computed-field-serializer](#computed-field-serializer) | standard | local | 0 |
| [config-dict-strict-forbid](#config-dict-strict-forbid) | standard | local | 0 |
| [discriminated-union-events](#discriminated-union-events) | standard | local | 0 |
| [field-constraints-ge-le-pattern](#field-constraints-ge-le-pattern) | basic | local | 0 |
| [field-validator-normalize](#field-validator-normalize) | standard | local | 0 |
| [generic-api-response](#generic-api-response) | advanced | local | 0 |
| [json-schema-generation](#json-schema-generation) | standard | local | 0 |
| [model-dump-serialization](#model-dump-serialization) | basic | local | 0 |
| [model-validator-cross-field](#model-validator-cross-field) | standard | local | 0 |
| [nested-models-order](#nested-models-order) | basic | local | 0 |
| [settings-from-env](#settings-from-env) | standard | local | 0 |
| [type-adapter-no-model](#type-adapter-no-model) | standard | local | 0 |
| [validation-error-handling](#validation-error-handling) | basic | local | 0 |

## 文档链接检查

`research/SOURCES.md` 与 `content/refs.json` 中的全部 URL 已用 curl 请求，均返回 HTTP 200（2026-12-14）。

## basic-model-parse-dict-json

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/basic_model_parse_dict_json.py`（等价于 `python examples/basic_model_parse_dict_json.py`）
- 退出码：0
- 完整输出：`reports/logs/basic_model_parse_dict_json.log`

```text
from dict : id=42 name='Ada' is_active=True tags=['admin']
id 类型   : int 42
from json : id=7 name='Linus' is_active=False tags=[]
默认值隔离: ['x'] []
失败类型  : ValidationError
1 validation error for User
id
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='abc', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/int_parsing
```

## computed-field-serializer

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/computed_field_serializer.py`（等价于 `python examples/computed_field_serializer.py`）
- 退出码：0
- 完整输出：`reports/logs/computed_field_serializer.log`

```text
python : {'unit_price': Decimal('19.90'), 'quantity': 3, 'tax_rate': Decimal('0.06'), 'total': Decimal('63.28')}
json   : {"unitPrice":"19.90","quantity":3,"taxRate":"0.06","total":"63.28"}
通过字段名也能构造: 2.12
```

## config-dict-strict-forbid

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/config_dict_strict_forbid.py`（等价于 `python examples/config_dict_strict_forbid.py`）
- 退出码：0
- 完整输出：`reports/logs/config_dict_strict_forbid.log`

```text
strip : 'Ada'
多余字段: extra_forbidden
strict 拒绝 '30': int_type
赋值校验: int_type
frozen : frozen_instance
可哈希 : True
```

## discriminated-union-events

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/discriminated_union_events.py`（等价于 `python examples/discriminated_union_events.py`）
- 退出码：0
- 完整输出：`reports/logs/discriminated_union_events.log`

```text
Click type='click' x=10 y=20
KeyPress type='key' key='Enter'
Scroll type='scroll' delta=-3.5
缺字段 : (0, 'click', 'y') missing
未知 type: union_tag_invalid
```

## field-constraints-ge-le-pattern

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/field_constraints_ge_le_pattern.py`（等价于 `python examples/field_constraints_ge_le_pattern.py`）
- 退出码：0
- 完整输出：`reports/logs/field_constraints_ge_le_pattern.log`

```text
合法: sku='ABC-1234' name='键盘' price=199.0 stock=50 discount=15.5 tags=[]
共 6 个错误:
  sku       string_pattern_mismatch String should match pattern '^[A-Z]{3}-\d{4}$'
  name      string_too_short   String should have at least 2 characters
  price     greater_than       Input should be greater than 0
  stock     greater_than_equal Input should be greater than or equal to 0
  discount  less_than_equal    Input should be less than or equal to 100
  tags      too_long           List should have at most 3 items after validation, not 4
```

## field-validator-normalize

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/field_validator_normalize.py`（等价于 `python examples/field_validator_normalize.py`）
- 退出码：0
- 完整输出：`reports/logs/field_validator_normalize.log`

```text
email='alice@example.com' username='alice' tags=['python', 'pydantic', 'web']
email: Value error, 邮箱格式不正确
username: Value error, 不能包含空格
```

## generic-api-response

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/generic_api_response.py`（等价于 `python examples/generic_api_response.py`）
- 退出码：0
- 完整输出：`reports/logs/generic_api_response.log`

```text
ok=True data=Page[User](items=[User(id=1, name='Ada')], total=1, page=1) error=None
data.items[0] 类型: User
sku='A' price=9.9
错误 loc: [('data', 'items', 0, 'id'), ('data', 'items', 0, 'name')]
```

## json-schema-generation

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/json_schema_generation.py`（等价于 `python examples/json_schema_generation.py`）
- 退出码：0
- 完整输出：`reports/logs/json_schema_generation.log`

```text
{
  "description": "搜索工具参数",
  "examples": [
    {
      "limit": 5,
      "query": "pydantic"
    }
  ],
  "properties": {
    "query": {
      "description": "搜索关键词",
      "minLength": 1,
      "title": "Query",
      "type": "string"
    },
    "limit": {
      "default": 10,
      "description": "返回条数",
      "maximum": 50,
      "minimum": 1,
      "title": "Limit",
      "type": "integer"
    },
    "sort": {
      "default": "relevance",
      "enum": [
        "relevance",
        "date"
      ],
      "title": "Sort",
      "type": "string"
    }
  },
  "required": [
    "query"
  ],
  "title": "SearchParams",
  "type": "object"
}

-> schema 断言通过：required / minimum / maximum / enum 均存在
```

## model-dump-serialization

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/model_dump_serialization.py`（等价于 `python examples/model_dump_serialization.py`）
- 退出码：0
- 完整输出：`reports/logs/model_dump_serialization.log`

```text
python 模式 : {'user_id': 1, 'name': 'Ada', 'nickname': None, 'created_at': datetime.datetime(2026, 1, 2, 3, 4, tzinfo=datetime.timezone.utc), 'scores': {'math': 99.5}}
json 模式   : {'user_id': 1, 'name': 'Ada', 'nickname': None, 'created_at': '2026-01-02T03:04:00Z', 'scores': {'math': 99.5}}
按别名      : {'userId': 1, 'name': 'Ada', 'created_at': datetime.datetime(2026, 1, 2, 3, 4, tzinfo=datetime.timezone.utc), 'scores': {'math': 99.5}}
只含部分字段: {'name': 'Ada', 'scores': {'math': 99.5}}
JSON 字符串 : {"userId":1,"name":"Ada","nickname":null,"created_at":"2026-01-02T03:04:00Z","scores":{"math":99.5}}
exclude_unset: {'name': 'NewName'}
```

## model-validator-cross-field

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/model_validator_cross_field.py`（等价于 `python examples/model_validator_cross_field.py`）
- 退出码：0
- 完整输出：`reports/logs/model_validator_cross_field.log`

```text
入住晚数: 4
Booking 失败: Value error, end 必须晚于 start
Register OK: s3cret
Register 失败: Value error, 两次密码不一致
```

## nested-models-order

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/nested_models_order.py`（等价于 `python examples/nested_models_order.py`）
- 退出码：0
- 完整输出：`reports/logs/nested_models_order.log`

```text
城市      : Shanghai
第二项    : sku='B2' qty=3 unit_price=20.0
订单总额  : 79.0
错误路径  : address.zip_code -> Field required
错误路径  : items.0.qty -> Input should be a valid integer, unable to parse string as an integer
```

## settings-from-env

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/settings_from_env.py`（等价于 `python examples/settings_from_env.py`）
- 退出码：0
- 完整输出：`reports/logs/settings_from_env.log`

```text
debug=True port=4201 allowed_hosts=['example.com', 'api.example.com']
port 类型: int
init 覆盖: 9000
非法端口: less_than_equal
```

## type-adapter-no-model

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/type_adapter_no_model.py`（等价于 `python examples/type_adapter_no_model.py`）
- 退出码：0
- 完整输出：`reports/logs/type_adapter_no_model.log`

```text
list[int]      : [1, 2, 3]
from json      : [4, 5, 6]
dict[str,float]: {'a': 1.5, 'b': 2.0}
TypedDict      : [{'x': 1, 'y': 2}]
dataclass      : Rect(w=3.0, h=4.0)
dump_json      : [1,2]
json_schema    : {'items': {'type': 'integer'}, 'type': 'array'}
错误 loc       : (0,)
```

## validation-error-handling

- 状态：`local`
- 命令：`/tmp/pydvenv/bin/python examples/validation_error_handling.py`（等价于 `python examples/validation_error_handling.py`）
- 退出码：0
- 完整输出：`reports/logs/validation_error_handling.log`

```text
错误数      : 3
API 错误体  :
[
  {
    "field": "username",
    "code": "string_too_short",
    "message": "长度太短",
    "input": "ab"
  },
  {
    "field": "age",
    "code": "int_parsing",
    "message": "必须是整数",
    "input": "abc"
  },
  {
    "field": "emails",
    "code": "list_type",
    "message": "必须是列表",
    "input": "a@b.com"
  }
]
原生 JSON   : [{"type":"string_too_short","loc":["username"],"msg":"String should have at leas ...
单条        : 数值过大
非法 JSON   : json_invalid
```

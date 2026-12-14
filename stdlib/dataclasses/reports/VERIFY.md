# VERIFY：dataclasses Gallery 案例验证记录

## 环境

- 日期：2026-12-14
- Python：3.10.13
- 依赖：见 `requirements.txt`
- 批量：`python3 scripts/verify_examples.py` → **9/9 passed**
- 状态汇总：local=9, external=0

## 汇总

| 案例 | verification | 退出码 |
|---|---|---|
| asdict-astuple | local | 0 |
| basic-dataclass | local | 0 |
| field-default-factory | local | 0 |
| frozen-immutable | local | 0 |
| inheritance-fields | local | 0 |
| kw-only-fields | local | 0 |
| make-dataclass-dynamic | local | 0 |
| post-init-validate | local | 0 |
| replace-copy | local | 0 |

## asdict-astuple

- 状态：`local`
- 命令：`python3 examples/asdict_astuple.py`
- 退出码：0
- 完整输出：`reports/logs/asdict_astuple.log`

```text
{'user': 'u', 'score': 1}
PASS
```

## basic-dataclass

- 状态：`local`
- 命令：`python3 examples/basic_dataclass.py`
- 退出码：0
- 完整输出：`reports/logs/basic_dataclass.log`

```text
Point(x=1, y=2) equal=True
PASS
```

## field-default-factory

- 状态：`local`
- 命令：`python3 examples/field_default_factory.py`
- 退出码：0
- 完整输出：`reports/logs/field_default_factory.log`

```text
ok isolated
PASS
```

## frozen-immutable

- 状态：`local`
- 命令：`python3 examples/frozen_immutable.py`
- 退出码：0
- 完整输出：`reports/logs/frozen_immutable.log`

```text
frozen ok
PASS
```

## inheritance-fields

- 状态：`local`
- 命令：`python3 examples/inheritance_fields.py`
- 退出码：0
- 完整输出：`reports/logs/inheritance_fields.log`

```text
Dog(name='n', breed='lab')
PASS
```

## kw-only-fields

- 状态：`local`
- 命令：`python3 examples/kw_only_fields.py`
- 退出码：0
- 完整输出：`reports/logs/kw_only_fields.log`

```text
Cfg(host='h', port=80)
PASS
```

## make-dataclass-dynamic

- 状态：`local`
- 命令：`python3 examples/make_dataclass_dynamic.py`
- 退出码：0
- 完整输出：`reports/logs/make_dataclass_dynamic.log`

```text
Row(a=1, b=2)
PASS
```

## post-init-validate

- 状态：`local`
- 命令：`python3 examples/post_init_validate.py`
- 退出码：0
- 完整输出：`reports/logs/post_init_validate.log`

```text
validated
PASS
```

## replace-copy

- 状态：`local`
- 命令：`python3 examples/replace_copy.py`
- 退出码：0
- 完整输出：`reports/logs/replace_copy.log`

```text
old=1 new=9
PASS
```

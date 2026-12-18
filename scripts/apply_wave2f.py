#!/usr/bin/env python3
"""Wave 2F upgrade: data-validation (jsonschema, rapidfuzz) + eval-observability (deepeval, langfuse, mlflow)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES: dict[str, dict] = {
    "data-validation/jsonschema": {
        "taxonomy": [
            {
                "id": "validate-data",
                "name": "检查 JSON 数据合不合格",
                "description": "用一份“结构说明书（JSON Schema）”判断任意字典或 JSON 是否合规：单次校验、指定标准版本批量复用，以及一次性扫出所有错误。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["basic", "最简一次校验"],
                    ["draft", "编译复用（Validator）"],
                    ["errors", "扫出全部错误与路径"],
                ],
            },
            {
                "id": "formats-refs",
                "name": "格式校验与公共结构复用",
                "description": "开启邮箱/网址等格式检查、注册手机号等自定义格式规则，以及用 `$ref` 在同一份 Schema 里复用地址等公共子结构。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["format", "邮箱与自定义格式"],
                    ["ref", "$ref 复用子结构"],
                ],
            },
            {
                "id": "schema-meta",
                "name": "先验 Schema 自己对不对与读懂常见报错",
                "description": "上线前先检查你写的规则本身有没有拼写错误，并熟悉五种最高频的校验失败关键字，方便翻译成给用户看的中文提示。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["meta", "校验 Schema 自身"],
                    ["failures", "五种高频失败对照"],
                ],
            },
            {
                "id": "llm-scenarios",
                "name": "拦截大模型工具调用参数（实战）",
                "description": "在真正执行大模型发来的工具调用前，用 JSON Schema 死死卡住必填项、数值上限和格式，防参数越界。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["tools", "大模型工具参数拦截"],
                ],
            },
        ],
        "cases": {
            "validate-dict-basic": {
                "title": "一行 validate() 校验字典：合格静默通过，缺字段或类型错立刻拦截",
                "goal": "收到外部接口、配置文件或前端传来的 JSON 字典时，手动写一堆 `if 'age' in data and isinstance(...)` 又啰嗦又容易漏。写一份 JSON Schema 交给 `jsonschema.validate(data, schema)`，一行就能把必填项和数据类型全部卡死。",
                "result_summary": "合法字典 `{name, age}` 静默通过；缺少 `age` 时抛出 `required` 错误；`age` 误传为字符串时抛出 `type` 错误。",
                "explain": [
                    {
                        "target": "validate(instance, schema) 的静默成功约定",
                        "text": "数据完全合规时 `validate()` 什么也不返回（返回 `None`）；只要有一处不合规就立刻抛出 `ValidationError`，非常适合写在入口守卫处。",
                    },
                    {
                        "target": "required 与 properties 分工",
                        "text": "`properties` 定义每个字段应该长什么样（如 `age` 必须是整数），但默认字段都是可选的——必须写进 `required` 列表里，缺失时才会报错。",
                    },
                    {
                        "target": "err.validator 快速定位违规类型",
                        "text": "捕获 `ValidationError` 后看 `err.validator` 就能知道是缺字段（`'required'`）还是类型不对（`'type'`），不用去解析英文报错句子。",
                    },
                ],
                "modify": [
                    {
                        "change": "禁止调用方多传未定义的野字段",
                        "how": "在 Schema 顶层加上 `'additionalProperties': False`，只要字典里出现未声明的键就会立刻报错。",
                    },
                    {
                        "change": "校验从磁盘读进来的 JSON 字符串",
                        "how": "先用 `data = json.loads(raw_text)` 转成 Python 字典，再把 `data` 传给 `validate(data, schema)`。",
                    },
                ],
                "limits": "`validate()` 每次调用都会重新解析一遍 Schema、默认不启用 `format` 检查（见邮箱格式案例），而且遇到第一个错误就会停下抛出；高频校验或需要收集全部错误时请改用 `Validator` 类。",
            },
            "draft-validator-class": {
                "title": "用 Draft202012Validator 编译一次 Schema，反复高速批量校验",
                "goal": "如果要在循环里校验上万条记录，或者只想拿一个 `True/False` 结果而不想写 `try/except`，直接实例化 `Draft202012Validator(schema)`：既明确锁死了 JSON Schema 2020-12 标准版本，又能反复调用 `is_valid()` 和 `validate()`。",
                "result_summary": "合法 `score` 通过 `is_valid()`；`120` 超出 `maximum` 返回 `False` 并抛出异常；同一个 Validator 实例成功复用校验多条数据。",
                "explain": [
                    {
                        "target": "显式指定 Draft202012Validator 的好处",
                        "text": "JSON Schema 有 Draft-07、2019-09、2020-12 等多个版本，关键字行为略有差异；显式选定 `Draft202012Validator` 能避免环境升级后默认版本变化带来的隐患。",
                    },
                    {
                        "target": "validator.is_valid(data) 返回布尔值",
                        "text": "不需要知道具体错在哪、只做快速分流（比如把合法和脏数据分到两个列表）时，直接用 `is_valid()` 比捕获异常干净得多。",
                    },
                    {
                        "target": "一次构造、多次复用",
                        "text": "在服务启动时把 Validator 构造好存成全局变量，每次请求到来直接调用，避免重复检查 Schema 自身带来的开销。",
                    },
                ],
                "modify": [
                    {
                        "change": "按 Schema 顶层的 `$schema` 字段自动选择对应 Draft 版本",
                        "how": "用 `from jsonschema.validators import validator_for`，调用 `cls = validator_for(schema); v = cls(schema)` 即可自动匹配。",
                    },
                    {
                        "change": "批量把 1000 条记录拆成“合格”与“不合格”两拨",
                        "how": "用列表推导式 `good = [x for x in rows if v.is_valid(x)]` 和 `bad = [x for x in rows if not v.is_valid(x)]`。",
                    },
                ],
                "limits": "当 Schema 未写明 `$schema` 字段时，顶层 `validate()` 会按库默认 Draft 推断；生产环境建议始终在 Schema 里写清 `$schema` 或显式实例化对应版本的 Validator 类。",
            },
            "iter-all-errors": {
                "title": "用 iter_errors() 一次扫出整份数据的全部错误，不用修一个再报一个",
                "goal": "用户填完一张 10 个字段的表单点提交，如果后端每次只报第 1 个错，用户得提交 4 次才能改完，体验极差！用 `validator.iter_errors(data)` 一次把所有违规项全扫出来打包返回，效率瞬间翻倍。",
                "result_summary": "对同时存在空 `name`、负 `age`、过短 `email`、多余 `extra` 的脏数据一次扫出全部 4 条错误，关键字涵盖 `minLength`、`minimum`、`additionalProperties`。",
                "explain": [
                    {
                        "target": "validator.iter_errors(data) 返回错误迭代器",
                        "text": "与 `validate()` 逢错即停不同，`iter_errors()` 会把整棵 JSON 树走完，把每一处不合规都作为独立的 `ValidationError` 对象逐条产出。",
                    },
                    {
                        "target": "对结果排序保证报错顺序稳定",
                        "text": "按 `(list(e.absolute_path), e.validator)` 排序后，每次返回的报错顺序完全确定，写自动化测试或给前端展示时不会忽前忽后。",
                    },
                    {
                        "target": "无错时迭代器为空",
                        "text": "`errors = list(v.iter_errors(data))` 为空列表就代表校验 100% 通过，非常适合接口层的统一参数校验中间件。",
                    },
                ],
                "modify": [
                    {
                        "change": "把所有错误拼成前端表单可直接标红的 `{字段路径: 错误原因}` 列表",
                        "how": "收集 `[{'field': '.'.join(map(str, e.absolute_path)) or 'root', 'rule': e.validator, 'msg': e.message} for e in v.iter_errors(data)]`。",
                    },
                    {
                        "change": "把收集到的全部错误一次性喂回大模型让它一轮改完",
                        "how": "用 `'\\n'.join(f'- {e.json_path}: {e.message}' for e in errors)` 拼成清单塞进下一轮纠错提示词，省掉多轮重试的 Token 费。",
                    },
                ],
                "limits": "当 Schema 中包含 `anyOf` 或 `oneOf` 联合分支时，单个字段失败可能会产出多条连带错误，给终端用户展示前建议按 `schema_path` 折叠或去重。",
            },
            "error-path-details": {
                "title": "读懂 ValidationError 里的路径与限制值，精准定位深层嵌套字段",
                "goal": "当三层嵌套的字典里 `user.profile.age` 填成了 `200` 报错时，光看一长串英文报错很难直接高亮到前端对应输入框。学会读取 `absolute_path`、`schema_path` 和 `validator_value`，就能把任何深层错误精准翻译成中文提示。",
                "result_summary": "`age=200` 触发 `maximum` 错误，精确读取出 `absolute_path` 为 `user.profile.age`、违规上限 `validator_value=150`。",
                "explain": [
                    {
                        "target": "err.absolute_path（出错字段在数据里的坐标）",
                        "text": "返回一个由键名和数组下标组成的队列（如 `['user', 'profile', 'age']`），用 `.` 拼起来就是人类一眼看懂的 `user.profile.age`（新版本也可直接读 `err.json_path`）。",
                    },
                    {
                        "target": "err.validator 与 err.validator_value",
                        "text": "`validator` 告诉你触犯了哪条规矩（`'maximum'`），`validator_value` 告诉你规矩里的具体门槛值（`150`），`err.instance` 则是用户实际填的脏值（`200`）。",
                    },
                    {
                        "target": "err.schema_path（触犯了 Schema 里的哪一行规则）",
                        "text": "调试复杂嵌套 Schema 时，`schema_path` 会标出规则在 Schema 字典里的位置，方便定位是不是规则本身写得太严。",
                    },
                ],
                "modify": [
                    {
                        "change": "把英文报错自动翻译成友好的中文表单提示",
                        "how": "根据 `err.validator` 查模板字典，例如 `'maximum': f'{path} 不能超过 {err.validator_value}（当前为 {err.instance}）'`。",
                    },
                    {
                        "change": "直接读取标准 JSONPath 字符串",
                        "how": "在 `jsonschema` 4.x 中可以直接访问 `err.json_path`，它会直接返回 `'$.user.profile.age'`。",
                    },
                ],
                "limits": "`err.message` 默认始终是英文技术描述，不适合直接弹给普通中文用户；面向最终用户时请结合 `absolute_path`、`validator` 和 `validator_value` 自行组装中文文案。",
            },
            "format-checker-email": {
                "title": "为什么写了 format: email 还是放行了乱填的邮箱？记得打开 FormatChecker！",
                "goal": "这是 `jsonschema` 排名第一的新手大坑：Schema 里明明写了 `'format': 'email'`，结果传 `'not-an-email'` 居然校验通过了！因为规范里 `format` 默认只当“注释”不强制检查，必须显式传入 `format_checker=FormatChecker()` 才会真正生效。",
                "result_summary": "不传 `FormatChecker` 时 `'not-an-email'` 仍返回 `is_valid=True`；传入 `FormatChecker()` 后立刻抛出 `format` 错误，合法邮箱正常通过。",
                "explain": [
                    {
                        "target": "为什么默认不校验 format？",
                        "text": "JSON Schema 2020-12 标准把 `format` 默认定义为“注解（annotation）”而非硬性断言，因此 `Draft202012Validator(schema)` 不传 `format_checker` 时会直接忽略所有 `format` 规则。",
                    },
                    {
                        "target": "显式开启：format_checker=FormatChecker()",
                        "text": "构造 Validator 时传入 `FormatChecker()`（或 `Draft202012Validator.FORMAT_CHECKER`），就会对内置支持的 `email`、`ipv4`、`date-time` 等格式执行严格校验。",
                    },
                    {
                        "target": "部分内置 format 需要额外可选依赖",
                        "text": "像 `email` 基础检查自带可用，而 `uri`、`date-time`、`idn-email` 等更复杂的格式往往需要安装 `jsonschema[format]` 扩展包才会生效。",
                    },
                ],
                "modify": [
                    {
                        "change": "把 `format_checker` 也顺手传给单次 `validate()` 函数",
                        "how": "写成 `validate(data, schema, format_checker=FormatChecker())` 即可生效。",
                    },
                    {
                        "change": "对邮箱做更严格的业务正则校验（比如只允许公司域名邮箱）",
                        "how": "在 Schema 字段里同时加上 `'pattern': r'^[^@\\s]+@company\\.com$'`，不依赖内置 `email` 的宽松检查。",
                    },
                ],
                "limits": "内置 `email` 检查只是轻量级校验，并不是完整的 RFC 5322 邮箱规范；如果业务对邮箱、URL 或日期格式有极高要求，请配合 `pattern` 正则或自定义 `FormatChecker`。",
            },
            "custom-format-checker": {
                "title": "用 @checker.checks('phone') 注册自定义手机号格式校验器",
                "goal": "JSON Schema 内置格式里没有“手机号”、“身份证号”或“订单号”这类业务格式。只要在 `FormatChecker()` 实例上用装饰器 `@checker.checks('phone')` 挂一个普通 Python 判断函数，Schema 里就能优雅地写 `'format': 'phone'` 并在各处复用。",
                "result_summary": "`'+8613800138000'` 通过自定义 `phone` 格式校验；`'abc-123'` 与过短号码均被精准拦截并抛出 `format` 错误。",
                "explain": [
                    {
                        "target": "@checker.checks('phone') 注册自定义规则",
                        "text": "被装饰的函数接收待检值 `val`，先确认 `isinstance(val, str)` 再用正则 `^\\+?[0-9]{8,15}$` 判断，返回 `True` 通过、`False` 触发 `ValidationError`。",
                    },
                    {
                        "target": "为什么先判断 isinstance(val, str)？",
                        "text": "按 JSON Schema 约定，`format` 只约束字符串类型，遇到非字符串时应放行（交给 `type: 'string'` 去报错），避免自定义函数里因为传进整数而抛 `TypeError` 崩溃。",
                    },
                    {
                        "target": "把复杂校验逻辑从 Schema 里解耦出来",
                        "text": "像身份证校验码计算、银行卡 Luhn 算法这种正则写不出来的规则，用自定义 `FormatChecker` 几行 Python 就能完美接入。",
                    },
                ],
                "modify": [
                    {
                        "change": "注册一个带校验位计算的自定义格式（如中国大陆 11 位手机号）",
                        "how": "写 `@checker.checks('cn_mobile') def is_cn_mobile(v): return isinstance(v, str) and bool(re.fullmatch(r'1[3-9]\\d{9}', v))`。",
                    },
                    {
                        "change": "让自定义校验函数里抛出的 `ValueError` 也自动转成 `ValidationError`",
                        "how": "在装饰器里声明 `raises=ValueError`，写成 `@checker.checks('iso_date', raises=ValueError)`，函数里直接调用 `date.fromisoformat(v)` 即可。",
                    },
                ],
                "limits": "自定义的 `format` 名字属于你自己的应用层约定，不会出现在标准元校验的已知格式列表中；如果把这份 Schema 发给其他语言的服务，对方也需要注册同名校验器才能生效。",
            },
            "ref-local-definitions": {
                "title": "用 $defs 和 $ref 复用公共子结构：写一次 Address，同时挂给家庭和公司地址",
                "goal": "一份人员或订单 Schema 里经常有“家庭地址”、“公司地址”、“收货地址”，结构一模一样，复制粘贴三遍既臃肿又难改。把地址定义在顶层 `$defs` 里，然后用 `{'$ref': '#/$defs/address'}` 引用，改一处处处生效。",
                "result_summary": "包含 `home` 和 `office` 两套地址的 `Person` 数据通过校验；当 `home.zip='ABC'` 不符合邮编正则时，精准报错 `absolute_path=home.zip`、`validator=pattern`。",
                "explain": [
                    {
                        "target": "$defs 公共组件库（Draft 2020-12 标准写法）",
                        "text": "在 Schema 顶层建一个 `$defs` 字典（老版本 Draft-07 里叫 `definitions`），把反复出现的子对象（如 `address`、`money`）集中定义在这里。",
                    },
                    {
                        "target": "{'$ref': '#/$defs/address'} 本地指针引用",
                        "text": "`#` 代表当前这份 Schema 自身，后面跟路径就能把 `address` 的全部规则原样引用到 `home` 和 `office` 字段上。",
                    },
                    {
                        "target": "报错路径依然精准落到具体字段（home.zip）",
                        "text": "即使规则写在 `$defs` 里，校验失败时 `absolute_path` 依然会准确指向 `home.zip` 而不是 `$defs.address.zip`，排障毫不迷路。",
                    },
                ],
                "modify": [
                    {
                        "change": "写出“无限层级递归结构”（比如目录树或评论回复树）",
                        "how": "在 `$defs.node` 的 `children` 数组项里引用自身 `{'$ref': '#/$defs/node'}`，就能校验任意深度的树形 JSON。",
                    },
                    {
                        "change": "在引用 `address` 的同时给公司地址单独加一个描述说明",
                        "how": "在 Draft 2020-12 中允许 `$ref` 与同级关键字并存，可直接写 `{'$ref': '#/$defs/address', 'description': '公司办公地址'}`。",
                    },
                ],
                "limits": "本案例仅演示“同一份文档内”的本地 `$ref` 引用；如果需要跨文件或引用远程 HTTP Schema，在 `jsonschema` 4.18+ 中需配合 `referencing.Registry` 显式配置本地检索表，不要让线上服务随意发外网拉 Schema。",
            },
            "check-schema-itself": {
                "title": "先验一验你写的 Schema 本身对不对（check_schema），别让规则语法错误混进线上",
                "goal": "万一你在写 JSON Schema 时手抖把 `'type': 'string'` 拼成了 `'type': 'strng'` 或 `'not-a-real-type'`，等到线上来请求才炸就晚了。用 `Draft202012Validator.check_schema(schema)` 提前给规则做体检，有错立刻抛 `SchemaError`。",
                "result_summary": "合法 Schema 通过 `check_schema` 校验并可用于后续数据检查；包含 `'type': 'not-a-real-type'` 的非法 Schema 被立刻拦下并抛出 `SchemaError`。",
                "explain": [
                    {
                        "target": "check_schema(schema) 区分“规则写错了”还是“数据传错了”",
                        "text": "它检查的是 Schema 自身是否符合 JSON Schema 元规范：规则写错抛 `SchemaError`，用户数据不合规才抛 `ValidationError`，两者截然分开。",
                    },
                    {
                        "target": "适合放在配置加载或 CI 单元测试里",
                        "text": "如果项目把几十份 JSON Schema 存在独立 `.json` 文件里，加一条 pytest 把所有文件过一遍 `check_schema`，提交代码时就能拦住拼写失误。",
                    },
                    {
                        "target": "注意：关键字拼错有时不会被元校验拦下",
                        "text": "JSON Schema 允许自定义扩展关键字，所以把 `'required'` 拼成 `'requried'` 可能被当成自定义注释忽略，而把标准关键字的值写错（如非法 `type`）则一定会被 `check_schema` 抓出来。",
                    },
                ],
                "modify": [
                    {
                        "change": "批量体检目录下所有的 `.schema.json` 文件",
                        "how": "用 `for p in Path('schemas').glob('*.json'): Draft202012Validator.check_schema(json.loads(p.read_text()))` 加入 CI 检查。",
                    },
                    {
                        "change": "在接收用户自定义 Schema 的平台里先校验再保存",
                        "how": "在保存接口里 `try: Draft202012Validator.check_schema(payload) except SchemaError as e: return 400, e.message`。",
                    },
                ],
                "limits": "构造 `Validator` 实例并在调用 `validate()` 时默认也会检查 Schema，但显式提前调用 `check_schema()` 能在服务启动或保存配置时就给出独立清晰的 `SchemaError` 提示。",
            },
            "common-validation-failures": {
                "title": "五种最高频校验失败速查：required / type / enum / minimum / additionalProperties",
                "goal": "想给接口写一套“把英文校验报错自动翻译成友好中文”的映射表，最先该覆盖哪些规则？本案例用同一份 Schema 依次触发最常见的五种失败关键字，把它们的 `err.validator` 名称和触发形态一次看透。",
                "result_summary": "五组测试数据依次精准触发 `required`、`type`、`enum`、`minimum`、`additionalProperties` 五种关键字，顺序与预期完全一致。",
                "explain": [
                    {
                        "target": "required（缺必填字段）与 additionalProperties（多了非法字段）",
                        "text": "一缺一多，合起来就能把请求字典的字段集合卡得严丝合缝，防止前端传错字段名（比如把 `user_id` 传成 `userId`）被静默忽略。",
                    },
                    {
                        "target": "type（类型不符）与 minimum（数值越界）",
                        "text": "`type` 拦住把数字传成字符串等类型错；`minimum`/`maximum` 拦住年龄为负数或评分超过 100 等业务范围越界。",
                    },
                    {
                        "target": "enum（不在允许的固定选项内）",
                        "text": "把状态、角色、分类锁死在给定列表里，防止出现大小写不一或凭空多出的非法取值。",
                    },
                ],
                "modify": [
                    {
                        "change": "写一个轻量中文报错翻译函数覆盖这五种高频错误",
                        "how": "建一个字典把 `required`/`type`/`enum`/`minimum`/`additionalProperties` 映射到中文格式化模板，其余兜底回退到 `err.message`。",
                    },
                    {
                        "change": "顺手加上字符串长度和数组个数限制",
                        "how": "在 Schema 字段上加 `minLength`/`maxLength`（字符串长度）以及 `minItems`/`maxItems`（数组长度）并加入映射表。",
                    },
                ],
                "limits": "当 Schema 使用 `oneOf` 或 `anyOf` 组合多个分支且全部失败时，`err.validator` 会变成 `'oneOf'`/`'anyOf'` 且报错信息较长，需要进一步遍历 `err.context` 查看每个子分支的具体失败原因。",
            },
            "llm-tool-args-validate": {
                "title": "实战：在执行大模型工具调用前，用 JSON Schema 拦截缺参、越界与脏格式",
                "goal": "大模型（Function Calling）吐出来的工具参数看似是 JSON，实则经常漏传必填项、把 `top_k` 填成 `999` 拖垮数据库，或者多塞莫名其妙的参数。本案例用本地模拟展示如何用 JSON Schema 逐轮拦下脏参数，直到第 3 轮拿到安全可执行的参数。",
                "result_summary": "第 1 轮拦下 `required` + `additionalProperties`；第 2 轮拦下 `maximum` + `format`；第 3 轮全部校验通过，产出可安全执行的 `search_docs` 参数。",
                "explain": [
                    {
                        "target": "同一份 JSON Schema 两用：既喂给大模型，又用来拦截大模型",
                        "text": "你传给 OpenAI/Claude `tools` 参数里的 `parameters` 本身就是标准 JSON Schema——直接拿同一份 Schema 实例化 `Draft202012Validator`，零重复定义就能在执行工具前做硬校验。",
                    },
                    {
                        "target": "开启 additionalProperties: False + FormatChecker()",
                        "text": "大模型特别爱“自作聪明”多传几个没定义的参数，或者把日期格式写歪；同时打开这两项可以把幻觉参数挡在工具执行之外。",
                    },
                    {
                        "target": "把收集到的错误拼成反馈送回下一轮对话",
                        "text": "用 `iter_errors()` 一次抓出本轮所有参数问题，以 `tool` 错误消息回传给大模型，它通常下一轮就能自动修正。",
                    },
                ],
                "modify": [
                    {
                        "change": "把它封装成通用工具执行网关 `safe_run_tool(name, args)`",
                        "how": "按工具名查表取出对应的 `Validator`，先校验 `args`；有错直接返回 `{'error': errors}` 给模型重试，无错再调用真实 Python 函数。",
                    },
                    {
                        "change": "限制字符串最大长度防止恶意或异常超长查询",
                        "how": "在 `query` 字段上加 `'minLength': 1, 'maxLength': 200`，避免模型把整篇文章塞进检索关键词里。",
                    },
                ],
                "limits": "本案例为纯本地模拟（无外网、无真实 LLM 调用），只验证参数拦截与多轮校验管线本身；接入真实大模型时，还需配合外层最大重试次数限制，防止模型陷入死循环。",
            },
        },
    },
    "data-validation/rapidfuzz": {
        "taxonomy": [
            {
                "id": "score-strings",
                "name": "给两段文字打相似度分（0～100）",
                "description": "选对打分尺子，分数才有意义：搞懂全串比对、子串比对、乱序词袋比对，以及省心的综合打分 `WRatio` / `QRatio`。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["ratio", "四种基础打分对比"],
                    ["convenience", "综合打分 WRatio / QRatio"],
                ],
            },
            {
                "id": "search-candidates",
                "name": "从候选名单里模糊找最像的项",
                "description": "输入有错别字或缩写也没关系：直接从几百几千条名单里捞出最像的第 1 名、前 K 名，并用分数门槛过滤掉“硬凑的假匹配”。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["extract", "找第 1 名与 Top-K"],
                    ["cutoff", "设分数门槛拒掉低分"],
                ],
            },
            {
                "id": "distance-matrix",
                "name": "算编辑步数与批量两两对比矩阵",
                "description": "计算一个词改几次能变成另一个词（编辑距离），以及用 `cdist` 一次性算出两组名单的两两相似度矩阵。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["distance", "编辑距离（Levenshtein）"],
                    ["cdist", "批量成对矩阵（cdist）"],
                ],
            },
            {
                "id": "i18n-dedupe",
                "name": "中文错别字匹配与近重复名单去重",
                "description": "直接处理 UTF-8 中文地址/地名纠错，以及把通讯录、标签库里长得很像的重复条目自动合并去重。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["chinese", "中文模糊纠错"],
                    ["dedupe", "近重复人名/标签去重"],
                ],
            },
            {
                "id": "llm-routing",
                "name": "零模型成本：把用户意图路由到本地工具",
                "description": "不用调大模型、不用联网，靠毫秒级本地模糊匹配把用户的自然语言指令快速路由到对应工具名。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["route", "本地工具模糊路由"],
                ],
            },
        ],
        "cases": {
            "fuzz-ratio-family": {
                "title": "一张表看懂四种核心打分器：ratio / partial / token_sort / token_set",
                "goal": "同样是比较两句话像不像，为什么有时候明明意思一样、只是前后词换了位置，分数却低得离谱？本案例把 `fuzz` 家族最常用的四个打分器并排跑一遍，帮你按场景一眼选对尺子。",
                "result_summary": "词序交换时 `token_sort_ratio` 和 `token_set_ratio` 明显高于普通 `ratio`；短查询匹配长串子串时 `partial_ratio` 远高于 `ratio`；四种分数并排输出直观对照。",
                "explain": [
                    {
                        "target": "ratio（全串逐字比）vs partial_ratio（子串包含比）",
                        "text": "`ratio` 要求两段话长度和内容整体都像；`partial_ratio` 专门解决“短词找长句”——只要短串能完整嵌在长串某个片段里就能拿高分。",
                    },
                    {
                        "target": "token_sort_ratio（先把词按字母排好序再比）",
                        "text": "把句子按空格拆词排序后再算分，专治“单词都一样只是前后顺序倒了”（如 `'New York Jets'` vs `'Jets New York'`）。",
                    },
                    {
                        "target": "token_set_ratio（按词集合去重后比）",
                        "text": "不仅忽略词序，还忽略重复词和多余修饰词，适合匹配“标题里多了副标题或重复词”的场景。",
                    },
                ],
                "modify": [
                    {
                        "change": "忽略大小写和标点符号干扰",
                        "how": "传入 `processor=utils.default_process`，会自动把两端转小写、去首尾空白并清掉非字母数字标点。",
                    },
                    {
                        "change": "中文整句想用词序无关的 `token_sort_ratio` 怎么办？",
                        "how": "先用 `jieba` 分词再用空格拼起来（`' '.join(jieba.cut(s))`），就能让 `token_*` 系列准确识别中文词语。",
                    },
                ],
                "limits": "`token_sort_ratio` 和 `token_set_ratio` 默认按英文空格分词，对没有空格的中文长句基本等同于普通 `ratio`；中文场景请优先选 `ratio`/`partial_ratio` 或先分词（见中文案例）。",
            },
            "wratio-qratio": {
                "title": "WRatio 与 QRatio 怎么选？搞懂智能加权打分和快速打分的区别",
                "goal": "看官方文档时常见 `fuzz.WRatio`（`extractOne` 的默认打分器）和 `fuzz.QRatio`，它们跟普通 `ratio` 到底差在哪？本案例通过大小写差异、长短子串和空字符串三个边界对比，让你彻底用明白。",
                "result_summary": "未加预处理时大小写不同导致 `QRatio` 偏低，加 `default_process` 后直达 100；长短子串场景下 `WRatio ≥ QRatio`；确认空串 `QRatio('', '') == 0`。",
                "explain": [
                    {
                        "target": "WRatio（Weighted Ratio，智能综合打分）",
                        "text": "会自动根据两段文本的长度差，在 `ratio`、`partial_ratio`、`token_sort`、`token_set` 之间择优并乘以合理折扣权重，不知道选哪个打分器时用它通常最省心。",
                    },
                    {
                        "target": "QRatio（Quick Ratio，轻量快速全串比）",
                        "text": "本质是快速全串比对，计算极快但不做子串或词序宽容；注意它与 `WRatio` 在 RapidFuzz 3.x 中默认不再自动做大小写清洗，需要显式传 `processor=utils.default_process`。",
                    },
                    {
                        "target": "空串边界约定（返回 0 而非 100）",
                        "text": "两个空字符串比对时 `QRatio('', '')` 返回 `0`，防止脏数据里的空单元格互相匹配成 100 分满分假阳性。",
                    },
                ],
                "modify": [
                    {
                        "change": "统一加上大小写与标点预处理",
                        "how": "引入 `from rapidfuzz import utils`，调用 `fuzz.WRatio(a, b, processor=utils.default_process)`。",
                    },
                    {
                        "change": "在需要向业务方解释“为什么这两条算 85 分”时替换 WRatio",
                        "how": "显式改用 `fuzz.ratio` 或 `fuzz.partial_ratio`，避免 `WRatio` 内部多策略切换导致分数难以直观解释。",
                    },
                ],
                "limits": "`WRatio` 虽然省心聪明，但内部会根据长度比自动切换算法并乘折扣系数，导致分数可解释性不如单一打分器；对规则透明度和严格阈值有要求时，请显式指定 `ratio`/`partial_ratio`/`token_*`。",
            },
            "process-extract-one": {
                "title": "用 process.extractOne() 从名单里一键捞出最相似的那一项",
                "goal": "用户输了一个拼写不规范或带感叹号的名字（如 `'NEW YORK jets!!!'`），想从标准候选名单里自动纠偏匹配到正规名称？用 `process.extractOne` 一行就能返回 `(最佳匹配词, 相似度分, 下标)`。",
                "result_summary": "`'cowboys'` 命中 `'Dallas Cowboys'`；带 `default_process` 预处理时 `'NEW YORK jets!!!'` 以满分 100 命中 `'New York Jets'`；同时验证无关查询在不设门槛时仍会硬返回最高分项。",
                "explain": [
                    {
                        "target": "返回三元组 (choice, score, index)",
                        "text": "不仅告诉你匹配到了哪个候选词和得了多少分，还顺带返回它在原列表里的下标 `index`（如果是字典则返回对应的 `key`），方便直接反查整条业务记录。",
                    },
                    {
                        "target": "processor=utils.default_process 抹平大小写与符号噪音",
                        "text": "把 `'NEW YORK jets!!!'` 自动规整成 `'new york jets'` 再比对，大小写混杂和多余标点再也不会拉低分数。",
                    },
                    {
                        "target": "不设门槛时“矮子里拔将军”的陷阱",
                        "text": "哪怕输入一串毫无关系的乱码，只要没传 `score_cutoff`，`extractOne` 依然会硬挑一个分数最高（比如 22 分）的项返回，而不是 `None`！",
                    },
                ],
                "modify": [
                    {
                        "change": "直接在“ID → 名称”字典里搜索，一步拿到对应的业务 ID",
                        "how": "把 `choices` 传成字典 `{'team_1': 'New York Jets', ...}`，返回的第三项就是匹配的键 `'team_1'`。",
                    },
                    {
                        "change": "线上必加：给匹配结果设一条最低及格线",
                        "how": "加上参数 `score_cutoff=75`，只要最高分低于 75 就干净地返回 `None`。",
                    },
                ],
                "limits": "`extractOne` 本身只负责找“当前名单里最像的一个”，不代表“它真的够像”；任何用于自动纠错或路由的生产代码，务必配合 `score_cutoff` 设好及格门槛。",
            },
            "process-extract-topk": {
                "title": "用 process.extract(..., limit=K) 返回前 K 个最像候选，做搜索联想下拉框",
                "goal": "很多时候只取第一名风险太大（比如输 `'New York'` 时可能对应好几支纽约球队）。用 `process.extract` 设 `limit=3`，按相似度从高到低一次返回前 K 个候选项，既适合做前端自动补全，也适合做人工复核候选列表。",
                "result_summary": "`'new york jets'` 的 Top-1 为 `New York Jets (100)`，Top-3 按分降序且涵盖同城/相近队名；`'Dallas'` 的 Top-1 准确命中 `Dallas Cowboys`。",
                "explain": [
                    {
                        "target": "process.extract(query, choices, limit=3)",
                        "text": "返回按分数降序排列的 `[(词, 分数, 下标), ...]` 列表，默认 `limit=5`，设为 `None` 则返回全部候选的排序结果。",
                    },
                    {
                        "target": "底层 C++ 实现 + 堆排提速",
                        "text": "当你只需要从几万条候选里取前 5 名时，RapidFuzz 底层用 C++ 维护小顶堆并自动剪枝，速度比纯 Python 算完再排序快几个数量级。",
                    },
                    {
                        "target": "适合做“人机协同”二次确认",
                        "text": "如果第 1 名和第 2 名分数很接近（比如 88 分 vs 85 分），把前 3 名都展示出来让用户点选，比盲目取第一名稳得多。",
                    },
                ],
                "modify": [
                    {
                        "change": "同时限制数量和最低分数（只返回 70 分以上的前 5 名）",
                        "how": "传入 `process.extract(query, choices, limit=5, score_cutoff=70)`，不足 5 条合格时只返回实际达标的几条。",
                    },
                    {
                        "change": "流式返回所有达标结果而不一次性排序（适合百万级名单）",
                        "how": "改用 `process.extract_iter(query, choices, score_cutoff=80)` 逐条产出达标项，内存占用极低。",
                    },
                ],
                "limits": "当候选列表达到数万甚至数十万条时，务必使用 RapidFuzz 内置的 C++ 打分器（如 `fuzz.ratio`/`fuzz.WRatio`）；如果传入自己写的纯 Python 函数作为 `scorer`，速度会大幅退化。",
            },
            "score-cutoff-filter": {
                "title": "用 score_cutoff 设好相似度及格线：不够像就干脆返回 None，绝不硬凑",
                "goal": "做模糊匹配最怕“指鹿为马”——用户搜一个库里压根没有的词，系统却硬塞回一个 35 分的毫不相干结果。给 `extractOne`、`extract` 或单个 `fuzz.ratio` 加上 `score_cutoff`，低于及格线直接拦截，顺带还能触发底层提前剪枝大幅提速！",
                "result_summary": "`cutoff=80` 时 `'alphabt'` 成功命中 `'alphabet'`；`cutoff=95` 对无关词返回 `None`；单个 `fuzz.ratio(..., score_cutoff=90)` 对不达标字符串直接返回 `0`。",
                "explain": [
                    {
                        "target": "extractOne / extract 里的 score_cutoff",
                        "text": "对 `extractOne`，所有候选都低于门槛时直接返回 `None`；对 `extract`，所有低分项自动被过滤掉，不会出现在结果列表里。",
                    },
                    {
                        "target": "fuzz.ratio(..., score_cutoff=90) 不仅过滤还加速",
                        "text": "RapidFuzz 底层发现两个字符串的长度差或前半段已经注定拿不到 90 分时，会直接中途放弃计算并返回 `0`，在大规模比对时能省掉大量 CPU。",
                    },
                    {
                        "target": "门槛数值怎么定比较合理？",
                        "text": "经验上：拼写微调/去重常用 `85`～`92`，宽松搜索联想常用 `65`～`75`，最好拿自己业务的一批正负样例实际画一遍分布来定。",
                    },
                ],
                "modify": [
                    {
                        "change": "用 `if match is None:` 优雅处理“未命中”分支",
                        "how": "写成 `m = process.extractOne(q, choices, score_cutoff=80); if not m: return '未找到匹配项'`。",
                    },
                    {
                        "change": "按命中分数分级处理（高分自动过，中分转人工，低分拒掉）",
                        "how": "先用 `score_cutoff=65` 捞出候选，若 `score >= 88` 自动采纳，`65 <= score < 88` 标为待人工复核。",
                    },
                ],
                "limits": "`score_cutoff` 的方向取决于打分器类型：对相似度打分器（`fuzz.*`）它代表**最低及格分（≥）**；但如果换成了编辑距离（`distance.Levenshtein.distance`），它代表**最大允许距离（≤）**，语义正好相反，切换时务必留神。",
            },
            "levenshtein-distance": {
                "title": "计算编辑距离（Levenshtein）：最少改几个字能把 A 变成 B，支持自定义权重",
                "goal": "除了 0～100 的相似度百分比，拼写检查和基因/日志比对经常需要知道精确的“最少增删改步数”（编辑距离）。用 `rapidfuzz.distance.Levenshtein` 既能算出精确整数步数，也能转成 0～1 归一化相似度，还能给“替换”单独加重罚分。",
                "result_summary": "`'kitten' → 'sitting'` 编辑距离精确为 `3`；相同字符串距离 `0`、归一化相似度 `1.0`；加重替换权重后距离大于等于默认距离。",
                "explain": [
                    {
                        "target": "Levenshtein.distance('kitten', 'sitting') == 3",
                        "text": "把 `k→s`（替换）、`e→i`（替换）、末尾加 `g`（插入），最少 3 步就能变过去，这就是经典的莱文斯坦编辑距离。",
                    },
                    {
                        "target": "normalized_similarity() 映射到 0.0～1.0",
                        "text": "把绝对步数按字符串长度归一化，完全一样是 `1.0`，完全不同是 `0.0`，方便跨长短字符串统一比较。",
                    },
                    {
                        "target": "weights=(insert, delete, replace) 自定义代价权重",
                        "text": "比如默认插入/删除/替换各算 1 步，传 `weights=(1, 1, 2)` 时一次替换算 2 步（相当于先删再插），这正是 `fuzz.ratio` 底层用的 InDel 距离规则。",
                    },
                ],
                "modify": [
                    {
                        "change": "允许相邻两个字母打反（如 `teh` → `the`）只算 1 步",
                        "how": "改用 `from rapidfuzz.distance import DamerauLevenshtein`，它把相邻字符换位也算作单次编辑，特别适合键盘打字纠错。",
                    },
                    {
                        "change": "查看具体的每一步编辑操作清单（哪里插了、哪里删了）",
                        "how": "调用 `Levenshtein.editops('kitten', 'sitting')`，会逐条列出每个位置的 `replace`/`insert`/`delete` 操作。",
                    },
                ],
                "limits": "编辑距离数值越小越相似（0 表示完全相同），与百分制相似度方向相反；把它作为 `scorer` 传给 `process.extract` 时，`score_cutoff` 会变成“最大允许步数”。",
            },
            "process-cdist-matrix": {
                "title": "用 process.cdist() 一次算出两组名单的成对相似度矩阵，批量比对提速百倍",
                "goal": "要把左表 500 个商品名和右表 1000 个商品名两两打分，在 Python 里写双层 `for` 循环既慢又难看。用 `process.cdist(queries, choices)` 一行直接算出 `|Q| × |C|` 二维相似度矩阵（底层 C++ 多线程并行），直接对接 NumPy 或聚类算法。",
                "result_summary": "算出 3×3 相似度矩阵，`apple↔apples`、`banana↔banan` 的高分明显区分于 `grape`；验证可显式指定 `scorer=fuzz.WRatio`。",
                "explain": [
                    {
                        "target": "process.cdist(queries, choices) 矩阵化批算",
                        "text": "返回一个 `len(queries) × len(choices)` 的二维 NumPy 数组（安装了 NumPy 时），第 `[i, j]` 格就是 `queries[i]` 和 `choices[j]` 的相似度。",
                    },
                    {
                        "target": "workers=-1 一键开启全核多线程加速",
                        "text": "C++ 底层释放了 Python GIL，传入 `workers=-1` 就能把电脑所有 CPU 核心全用起来，几千×几千的矩阵往往毫秒级算完。",
                    },
                    {
                        "target": "轻松对接 NumPy 找每行最佳匹配或热力图",
                        "text": "拿到矩阵后 `mat.argmax(axis=1)` 一步找出每个查询的最像下标，`mat.max(axis=1)` 一步取出最高分。",
                    },
                ],
                "modify": [
                    {
                        "change": "开启多核并行并过滤掉低于 70 分的杂项（填 0）",
                        "how": "调用 `process.cdist(queries, choices, scorer=fuzz.WRatio, score_cutoff=70, workers=-1)`。",
                    },
                    {
                        "change": "算出单组名单内部的两两相似度，用来做文本聚类",
                        "how": "把同一列表传两次 `process.cdist(items, items)` 得到对称矩阵，再用 `100 - mat` 转成距离矩阵交给 `scikit-learn` 聚类。",
                    },
                ],
                "limits": "结果矩阵的内存和耗时按 `|Q| × |C|` 乘积增长（例如 10 万 × 10 万会爆内存）；超大规模比对请先按首字/前缀/向量召回分块，再对候选小批量调用 `cdist`。",
            },
            "chinese-fuzzy-match": {
                "title": "中文地址与区名模糊匹配：自动纠正错别字，精准命中简写子串",
                "goal": "用户填收货地址时经常打错字（把「北京市朝阳区」打成「北进市朝阳区」），或者只写半截（「南山区」对应「深圳市南山区」）。RapidFuzz 原生支持 UTF-8 中文字符，选对 `ratio` 和 `partial_ratio` 就能轻松兜底。",
                "result_summary": "错别字查询「北进市朝阳区」用 `ratio` 高分（≥80）命中「北京市朝阳区」；简写子串「南山区」用 `partial_ratio` 以满分 100 命中「深圳市南山区」。",
                "explain": [
                    {
                        "target": "原生按 Unicode 汉字字符计算，无需额外转码",
                        "text": "RapidFuzz 直接以每个汉字为一个字符单位算编辑距离，不会像旧库那样把 UTF-8 多字节劈碎，中文开箱即用。",
                    },
                    {
                        "target": "全称纠错用 ratio，简称/区名匹配用 partial_ratio",
                        "text": "「北进市朝阳区」和「北京市朝阳区」长度相同只错 1 个字，`ratio` 最准；「南山区」只是「深圳市南山区」的后半段，用 `partial_ratio` 才能拿到高分。",
                    },
                    {
                        "target": "避免对无空格中文使用 token_* 打分器",
                        "text": "中文地址中间没空格，`token_sort_ratio` 拆不出词来，直接用 `ratio` 和 `partial_ratio` 组合反而最干净高效。",
                    },
                ],
                "modify": [
                    {
                        "change": "忽略地址里的“省/市/区/自治区”后缀差异",
                        "how": "传自定义 `processor=lambda s: re.sub(r'[省市区县\\s]+', '', s)`，让「北京朝阳」和「北京市朝阳区」直接满分命中。",
                    },
                    {
                        "change": "同时解决同音错别字（比如把「朝阳」打成「朝洋」）",
                        "how": "如果字形完全不同但读音相同，可配合 `pypinyin` 先把地址转拼音再算一层模糊分做加权融合。",
                    },
                ],
                "limits": "纯字面相似度完全不懂语义或别称（比如它不知道「羊城」就是「广州」、「魔都」就是「上海」）；需要理解同义词或别称时，请结合别名词典或向量检索（Embedding）。",
            },
            "dedupe-near-names": {
                "title": "通讯录与标签库近重复去重：自动合并多余空格、完全重复与英文拼写手误",
                "goal": "从多个表格合并客户名单或文章标签时，经常出现 `' 张伟 '`、`'张伟'`、`'Alice Smith'`、`'Alice Smth'` 这种“肉眼一看就是同一个”的脏数据。用 `fuzz.WRatio` 配一个合理门槛扫一遍，就能把近重复条目自动归并到代表项下。",
                "result_summary": "空白归一化后「张伟」只保留一条；拼写少字母的 `'Alice Smth'` 因高于门槛被合并进 `'Alice Smith'`；同时打印两两 `WRatio` 分数便于调门槛。",
                "explain": [
                    {
                        "target": "第一步先做轻量文本归一化（strip / 大小写）",
                        "text": "先去掉首尾多余空格和连续空白，把低级格式差异消掉，再交给模糊打分处理真正的拼写手误。",
                    },
                    {
                        "target": "贪心代表项去重循环",
                        "text": "维护一个 `kept` 代表项列表，每来一条新记录就和已有代表项比 `WRatio`；只要与某条代表项分数 `≥ 门槛` 就视为重复丢弃（或记录映射关系），否则作为新代表项收进来。",
                    },
                    {
                        "target": "适合中小规模标签/人名清洗",
                        "text": "几百到几千条标签、公司名或菜单名跑完只需几十毫秒，比人工肉眼核对省事得多。",
                    },
                ],
                "modify": [
                    {
                        "change": "保留“被合并项 → 标准名”的映射表，方便同步清洗业务订单表",
                        "how": "丢弃重复项时顺手记录 `alias_map[raw] = matched_rep`，之后用 `alias_map` 把历史数据里的脏名统一替换成标准名。",
                    },
                    {
                        "change": "用 RapidFuzz 内置的 `process.dedupe` 风格的 `extractOne` 加速判断",
                        "how": "把内层循环换成 `if not process.extractOne(name, kept, scorer=fuzz.WRatio, score_cutoff=85): kept.append(name)`。",
                    },
                ],
                "limits": "模糊去重只是字符级清洗，不是真正的“实体解析”（无法判断「张三」和「Zhang San」或简繁体、中英文音译是不是同一个人）；且对超短词（如两字中文名「张伟」vs「张明」）门槛设低了极易误合并。",
            },
            "route-query-to-tools": {
                "title": "零大模型、零外网：用本地模糊匹配把自然语言查询秒级路由到工具名",
                "goal": "不是每次意图识别都非得花钱等 2 秒调一次大模型！对于固定几十个快捷命令或本地工具，把每个工具的中文关键词描述放进字典，用 `partial_ratio` + `score_cutoff` 就能在不到 1 毫秒内完成离线路由，没命中再兜底交给大模型。",
                "result_summary": "5 条业务自然语言查询全部精准路由到对应的本地工具名；无关乱码因分数低于 `score_cutoff` 干净返回 `None`。",
                "explain": [
                    {
                        "target": "工具名 → 描述短语的路由表设计",
                        "text": "把每个工具的常见用户说法（如 `'查询天气 温度 降雨'`、`'计算汇率 美元 人民币'`）写成描述串，作为候选池供模糊匹配。",
                    },
                    {
                        "target": "partial_ratio 抓住长句里的核心动作词",
                        "text": "用户可能说“帮我查一下明天北京的天气怎么样”，只要句中出现与工具描述高度重合的子串，`partial_ratio` 就能把它稳稳捞出来。",
                    },
                    {
                        "target": "score_cutoff 充当“快速通道闸门”",
                        "text": "高分命中直接零成本执行本地工具，返回 `None` 时再交给语义向量检索或大模型做深度意图理解——这就是工程里经典的“级联路由（Cascading Router）”。",
                    },
                ],
                "modify": [
                    {
                        "change": "为每个工具配置多条同义例句提升召回率",
                        "how": "把字典展开成 `(例句, 工具名)` 列表去匹配，命中某条例句后反查对应工具名，比把所有词堆在一行更精准。",
                    },
                    {
                        "change": "设置双门槛：高分直通、低分回退大模型",
                        "how": "`score >= 85` 直接调用工具，`< 85` 时打印 `fallback_to_llm` 并转交大模型分类器处理。",
                    },
                ],
                "limits": "基于字面相似度的本地路由完全不理解深层语义或反话（比如“千万别查天气”依然会命中“查天气”）；它只适合作为高频确定指令的快速前置分流，复杂语义路由仍需分类器或大模型。",
            },
        },
    },
    "eval-observability/deepeval": {
        "taxonomy": [
            {
                "id": "testcase",
                "name": "组装评测测试用例",
                "description": "把大模型的一次问答（用户提问、模型实际回答、参考答案、检索到的知识片段）打包成标准的 `LLMTestCase`。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["build", "构造标准测试用例"],
                ],
            },
            {
                "id": "metrics",
                "name": "定义打分指标（本地规则 & 大模型裁判）",
                "description": "既可以写零成本、离线可跑的自定义规则指标，也了解 `GEval`、`AnswerRelevancy` 等依赖大模型裁判的高级指标怎么配置。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["geval", "GEval 通用裁判指标"],
                    ["custom", "零成本自定义规则指标"],
                    ["relevancy", "回答相关性指标"],
                ],
            },
            {
                "id": "assert",
                "name": "执行单条断言与批量评测",
                "description": "像写 `pytest` 单元测试一样用 `assert_test` 卡住单条回答质量，或用 `evaluate` 一次性批量跑完整套评测集。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["assert", "单条质量断言"],
                    ["batch", "批量跑评测集"],
                ],
            },
            {
                "id": "common",
                "name": "环境导入与依赖检查",
                "description": "验证 `deepeval` 安装就绪，确认核心测试类可正常导入。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["import", "安装与版本自检"],
                ],
            },
        ],
        "cases": {
            "build-llm-test-case": {
                "title": "构造标准 LLMTestCase：把提问、实际回答、标准答案和 RAG 上下文打包好",
                "goal": "给大模型做自动化评测（Eval）的第一步，是把一次对话涉及的所有证据统一装进 `LLMTestCase`。装好之后，不管是自己写的关键词检查，还是官方的幻觉/相关性指标，全都能直接拿它来打分。",
                "result_summary": "成功构造包含 `input`、`actual_output`、`expected_output` 和 `retrieval_context` 的 `LLMTestCase`，打印并断言核心字段完全一致。",
                "explain": [
                    {
                        "target": "input 与 actual_output（必填核心对）",
                        "text": "`input` 是用户发来的问题，`actual_output` 是你被测大模型实际吐出来的回答——所有指标至少都要看这一对。",
                    },
                    {
                        "target": "expected_output（参考标准答案，可选）",
                        "text": "当你有人工写好的标准答案（Golden Answer）时填进来，用来跑正确性、关键词覆盖或语义一致性评测。",
                    },
                    {
                        "target": "retrieval_context（知识库召回片段列表，RAG 必传）",
                        "text": "做 RAG 问答评测时，把向量库检索出来的文档列表塞进这里，忠实度（Faithfulness）和幻觉指标靠它来核对模型有没有胡编乱造。",
                    },
                ],
                "modify": [
                    {
                        "change": "把线上真实日志批量转成 `LLMTestCase` 列表",
                        "how": "读取 JSONL 评测集文件，循环 `[LLMTestCase(input=r['q'], actual_output=my_app(r['q']), expected_output=r['ans']) for r in rows]`。",
                    },
                    {
                        "change": "给 Agent 工具调用评测补充 `tools_called` 字段",
                        "how": "引入 `ToolCall`，在构造 `LLMTestCase` 时传入 `tools_called=[ToolCall(name='search')]` 和 `expected_tools=[...]`。",
                    },
                ],
                "limits": "`LLMTestCase` 支持的可选字段（如多轮对话、工具调用、多模态上下文）会随 DeepEval 版本持续扩展，不同指标对必填字段的要求也不一样（缺少所需字段时会在 `measure()` 阶段报错）。",
            },
            "custom-keyword-metric": {
                "title": "写一个零 API 费、离线秒跑的自定义打分指标（继承 BaseMetric）",
                "goal": "不是所有大模型评测都得花钱调 GPT-4 当裁判！很多基础底线（比如必须包含关键实体、不能出现违禁词、JSON 格式必须合法）自己写一个继承 `BaseMetric` 的规则指标，0 成本、毫秒级跑完，特别适合挂在本地 Git CI 里每次提交都跑。",
                "result_summary": "使用自定义 `KeywordOverlapMetric(threshold=0.5)` 对样例打分，打印 `score`、`success=True` 与 `reason`，断言通过阈值。",
                "explain": [
                    {
                        "target": "继承 BaseMetric 的三个核心要素",
                        "text": "自定义指标只需实现 `measure(test_case)` 计算出 0～1 的 `self.score`、算出布尔值 `self.success = self.score >= self.threshold`，并写上一句可读的 `self.reason` 解释为什么给这个分。",
                    },
                    {
                        "target": "m.measure(tc) 与 m.is_successful()",
                        "text": "既可以单独调 `measure()` 拿数值分和理由做离线分析，也可以无缝塞进官方的 `assert_test()` 和 `evaluate()` 流水线里。",
                    },
                    {
                        "target": "确定性 100%，不抖动、不花钱",
                        "text": "大模型裁判（LLM-as-a-Judge）每次跑分可能轻微波动，而规则指标每次结果完全一致，最适合守住底线回归测试。",
                    },
                ],
                "modify": [
                    {
                        "change": "写一个“禁止出现敏感词/免责声明必须存在”的合规检查指标",
                        "how": "在 `measure()` 里检查违禁词列表，命中任意一个就设 `self.score = 0.0; self.reason = f'命中违禁词: {hit}'`，否则 `1.0`。",
                    },
                    {
                        "change": "给异步批量评测补上 `a_measure()` 方法",
                        "how": "在自定义子类里加一个 `async def a_measure(self, tc): return self.measure(tc)`，就能在 `evaluate()` 默认并发模式下流畅运行。",
                    },
                ],
                "limits": "词重叠这类规则指标只看字面命中、不懂语义同义词（比如「首都」和「京城」算不重合），最适合用来守确定性底线或做离线 CI 冒烟测试，复杂语义质量仍需配合大模型裁判指标。",
            },
            "assert-test-custom-metric": {
                "title": "用 assert_test() 把大模型质量门槛直接写进 pytest 自动化测试",
                "goal": "改完一句 System Prompt，怎么防止把原本答得很好的老问题给改坏了？用 `deepeval.assert_test(tc, [metric])`，把大模型回答评测变成跟普通单元测试一模一样的断言：达标就绿灯放行，不达标立刻红灯拦住。",
                "result_summary": "用 `KeywordOverlapMetric(threshold=0.5)` 校验 `'hello world'` 对参考 `'hello'` 的覆盖度，`assert_test` 顺利通过且无异常。",
                "explain": [
                    {
                        "target": "assert_test(test_case, [metric1, metric2])",
                        "text": "可以一次传入多个指标（比如“关键词覆盖 ≥ 0.5”且“无违禁词”），所有指标全部达标才算通过，任何一项不达标就会直接抛出断言失败。",
                    },
                    {
                        "target": "原生兼容 pytest 和 deepeval test run",
                        "text": "把这段代码放进 `test_llm.py` 的 `def test_xxx():` 函数里，直接跑 `pytest` 或 `deepeval test run test_llm.py` 就能集成到 CI/CD 流水线。",
                    },
                    {
                        "target": "把“凭感觉看几条回复”升级成可复现的回归护栏",
                        "text": "每次换模型、调温度或改 Prompt 前后跑一遍，有没有退化一眼便知。",
                    },
                ],
                "modify": [
                    {
                        "change": "在一条用例上同时挂多个指标联合把关",
                        "how": "把 `[metric]` 扩展成 `[KeywordOverlapMetric(0.5), FormatValidMetric(), NoForbiddenWordMetric()]`。",
                    },
                    {
                        "change": "用 `pytest.mark.parametrize` 驱动几十条测试问答",
                        "how": "在 pytest 文件里把问答对列表交给 `@pytest.mark.parametrize('q,expected', CASES)`，每条自动生成一条独立测试结果。",
                    },
                ],
                "limits": "只要指标列表中任意一项低于阈值，`assert_test` 就会抛出 `AssertionError` 终止当前测试函数；如果要完整跑完 100 条用例再统一汇总通过率，请改用 `evaluate()`。",
            },
            "failing-assert-demo": {
                "title": "看一眼断言失败长什么样：阈值卡死不达标回答，防止烂回复溜进线上",
                "goal": "好的评测测试不仅要看“通过时绿灯”，更要亲自验证“答非所问时确实会红灯拦截”！本案例故意传入毫不相干的回答 `'zzz'` 并设 `threshold=0.9`，演示 `assert_test` 捕获失败的完整行为。",
                "result_summary": "模型回答 `'zzz'` 远低于期望 `'apple banana'` 的 `0.9` 阈值，`assert_test` 按预期抛出异常并被成功捕获验证。",
                "explain": [
                    {
                        "target": "反例测试（Negative Test）的意义",
                        "text": "很多自写评测脚本因为逻辑 Bug 永远返回通过；专门跑一条明显答错的用例确认 `assert_test` 真的会抛错，才能放心把它当质量门禁。",
                    },
                    {
                        "target": "threshold 阈值决定严格程度",
                        "text": "阈值从 0.5 提到 0.9 后，只有几乎覆盖全部期望关键词的回答才能过关，适合根据不同业务容忍度灵活调节。",
                    },
                    {
                        "target": "失败异常里自带 metric.reason 诊断信息",
                        "text": "抛出 `AssertionError` 时会把具体得分、阈值和 `reason` 一并打出来，在 CI 日志里一眼就能定位哪条用例挂了、为什么挂。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 pytest 里用 `pytest.raises(AssertionError)` 验证自定义指标的拦错能力",
                        "how": "写 `with pytest.raises(AssertionError): assert_test(bad_tc, [metric])`，把指标本身的单元测试也完善起来。",
                    },
                    {
                        "change": "失败时顺手把 `tc.input` 和 `tc.actual_output` 记录到错题本",
                        "how": "在 `except AssertionError` 里把失败样本追加写入 `failed_cases.jsonl`，方便后续集中做 Bad Case 分析。",
                    },
                ],
                "limits": "本案例是故意构造的失败演示；真实业务中请避免把阈值盲目设到 `1.0`（尤其是带语义波动的大模型指标），否则极易造成 CI 频繁误报。",
            },
            "evaluate-batch-custom": {
                "title": "用 evaluate() 批量跑整套评测集，一次产出汇总评测结果",
                "goal": "上线前要一次跑 50 条或 500 条评测用例，用 `assert_test` 遇到第 1 条失败就中断显然不够看。用 `deepeval.evaluate(test_cases=cases, metrics=metrics)` 可以一口气跑完所有样本，完整保留每一条的得分和通过状态。",
                "result_summary": "对 2 条 `LLMTestCase` 批量运行 `KeywordOverlapMetric(threshold=0.4)`，顺利返回 `EvaluationResult` 汇总对象。",
                "explain": [
                    {
                        "target": "evaluate(test_cases=..., metrics=...) 批跑引擎",
                        "text": "它会对每条用例逐一运行所有指定指标，哪怕中途某些用例不达标也不会中断，而是跑完全集并打印清晰的终端汇总报表。",
                    },
                    {
                        "target": "返回结构化的 EvaluationResult 对象",
                        "text": "你可以遍历 `result.test_results` 算出整体通过率、平均分，或者筛出所有失败样本导出成 CSV/JSON 报表。",
                    },
                    {
                        "target": "自定义指标与官方指标可自由混排",
                        "text": "同一个 `metrics` 列表里既能放零成本的本地规则指标，也能放 `GEval` 等大模型指标，一次批跑拿到多维度体检表。",
                    },
                ],
                "modify": [
                    {
                        "change": "把批跑结果里的整体通过率算出来，用于 CI 质量卡点（如通过率 ≥ 90%）",
                        "how": "统计 `pass_rate = sum(r.success for r in result.test_results) / len(result.test_results)`，低于 0.9 时让流水线告警。",
                    },
                    {
                        "change": "关闭本地 `.deepeval` 缓存或控制并发数",
                        "how": "通过 `deepeval.evaluate.AsyncConfig(run_async=True, max_concurrent=5)` 控制并发节奏，避免调外部裁判模型时触发限流。",
                    },
                ],
                "limits": "运行 `evaluate()` 时 DeepEval 可能会在当前目录写入本地 `.deepeval` 缓存或临时结果文件，建议把 `.deepeval/` 加入 `.gitignore`。",
            },
            "geval-requires-llm": {
                "title": "用 GEval 定义中文自然语言评分标准（需配置大模型 API Key）",
                "goal": "想评判“回答是不是够专业、有没有跑题、逻辑清不清晰”这类没法写死规则的软标准？`GEval` 让你直接用一句自然语言（如「答案是否正确」）当评分标准，由大模型充当裁判给出 0～1 分和打分理由；无密钥时脚本诚实跳过，绝不伪造分数。",
                "result_summary": "未配置 `OPENAI_API_KEY` 时打印清晰的 `SKIP/EXTERNAL` 环境要求说明并安全退出；配置密钥后实跑 `GEval` 对 `1+1? → 2` 打分断言。",
                "explain": [
                    {
                        "target": "GEval(name=..., criteria=..., evaluation_params=...)",
                        "text": "只需用大白话写清 `criteria`（评分标准），再告诉它评审时要看哪些字段（如 `input`、`actual_output`、`expected_output`），GEval 会自动生成思维链评分步骤（CoT）来打分。",
                    },
                    {
                        "target": "为什么无密钥时选择诚实 SKIP 而不是 Mock 一个假分数？",
                        "text": "大模型裁判的分数反映真实语义质量，编造假分数毫无意义；脚本先检查 `OPENAI_API_KEY`，缺密钥时明确提示需要什么环境变量。",
                    },
                    {
                        "target": "适合评测开放式生成任务",
                        "text": "摘要质量、客服语气礼貌度、代码解释易懂度这类“没有唯一标准答案”的任务，正是 GEval 最擅长的主场。",
                    },
                ],
                "modify": [
                    {
                        "change": "把 GEval 的裁判模型换成便宜模型或本地 Ollama / DeepSeek",
                        "how": "传入 `model='gpt-4o-mini'`，或继承 `DeepEvalBaseLLM` 包装任意 OpenAI 兼容接口传给 `GEval(..., model=my_llm)`。",
                    },
                    {
                        "change": "把模糊的 `criteria` 换成明确的 `evaluation_steps` 提高打分稳定性",
                        "how": "用 `evaluation_steps=['1. 核对核心事实是否与参考答案一致', '2. 检查是否包含自相矛盾的表述']` 替代宽泛的一句话标准。",
                    },
                ],
                "limits": "`GEval` 默认调用 OpenAI 模型，需要配置有效 `OPENAI_API_KEY`、外网访问并会产生 Token 费用；且大模型当裁判存在轻微非确定性波动，建议对关键指标多次抽样或固定低温。",
            },
            "answer-relevancy-requires-llm": {
                "title": "用 AnswerRelevancyMetric 检查大模型有没有“答非所问”（需 API Key）",
                "goal": "大模型有时候虽然说的话全是对的，但压根没回答用户问的点（答非所问或扯一堆废话）。`AnswerRelevancyMetric` 会自动把模型回答拆成若干陈述句，逐句判断与用户提问的相关比例；无密钥时同样诚实跳过。",
                "result_summary": "无 `OPENAI_API_KEY` 时输出 `SKIP/EXTERNAL` 说明并正常结束；配置密钥后实跑 `AnswerRelevancyMetric(threshold=0.5)` 校验巴黎问答相关性。",
                "explain": [
                    {
                        "target": "AnswerRelevancyMetric 的打分逻辑",
                        "text": "它不需要你提前写标准答案 `expected_output`——只看 `input` 和 `actual_output`，算出“回答里紧扣问题的句子数 ÷ 总句子数”，直接揪出废话和跑题。",
                    },
                    {
                        "target": "与 RAG 忠实度指标形成黄金搭档",
                        "text": "上线 RAG 客服时，通常用 `AnswerRelevancyMetric` 查“有没有答到点子上”，再配 `FaithfulnessMetric` 查“有没有瞎编资料里没写的内容”。",
                    },
                    {
                        "target": "诚实的外部依赖门控",
                        "text": "检测到环境没有 `OPENAI_API_KEY` 时立刻跳过外部请求并打印配置提示，确保离线环境运行脚本零报错。",
                    },
                ],
                "modify": [
                    {
                        "change": "让裁判给出更详细的扣分原因，方便优化 Prompt",
                        "how": "构造时保持默认 `include_reason=True`，跑完后打印 `m.score` 和 `m.reason` 查看具体哪句话被判定为跑题。",
                    },
                    {
                        "change": "只把极度跑题的回答标为失败，放宽门槛减少误杀",
                        "how": "把 `threshold=0.5` 调整到 `0.6`～`0.7`，或在严格客服问答场景调高到 `0.8`。",
                    },
                ],
                "limits": "依赖外部 LLM API 与网络连接，会消耗一定额度；对于简短的寒暄或开放式头脑风暴问答，相关性公式可能会偏严格。",
            },
            "import-probe": {
                "title": "环境自检：确认 deepeval 版本与核心测试类可正常导入",
                "goal": "`deepeval` 依赖链较长（涵盖 Pydantic、Rich、Pytest 插件及评估引擎），在新虚拟环境或容器里装完包后，先跑一遍最小导入探针，确认版本号和 `LLMTestCase` 都能无冲突加载，再开始写评测用例。",
                "result_summary": "成功导入 `deepeval` 与 `LLMTestCase`，打印当前版本号并输出 `OK`。",
                "explain": [
                    {
                        "target": "import deepeval + getattr(deepeval, '__version__', '?')",
                        "text": "快速确认当前 Python 环境里装的是哪个版本的 `deepeval`，排查因版本差异导致的 API 参数变动（如 v1/v2 接口微调）。",
                    },
                    {
                        "target": "from deepeval.test_case import LLMTestCase",
                        "text": "验证最核心的数据结构模块能顺利加载，没有出现依赖包版本冲突（例如 Pydantic v1/v2 冲突）。",
                    },
                    {
                        "target": "完全离线、零密钥即可验证安装健康度",
                        "text": "不发起任何网络请求，几百毫秒内就能确认环境底座没问题。",
                    },
                ],
                "modify": [
                    {
                        "change": "顺手检查常用指标模块和 pytest 插件是否都就绪",
                        "how": "额外加上 `from deepeval.metrics import GEval, AnswerRelevancyMetric` 和 `from deepeval import evaluate, assert_test` 一起探测。",
                    },
                    {
                        "change": "在 CI 启动阶段关闭 DeepEval 的匿名遥测上报",
                        "how": "在运行命令前设置环境变量 `export DEEPEVAL_TELEMETRY_OPT_OUT=YES`，避免内网环境等待遥测超时。",
                    },
                ],
                "limits": "`deepeval` 安装时会拉取较多第三方依赖，在极简容器镜像里可能增加镜像体积；另外纯导入成功只代表包已就绪，使用官方 LLM 指标仍需额外配置 API Key。",
            },
        },
    },
    "eval-observability/langfuse": {
        "taxonomy": [
            {
                "id": "trace",
                "name": "记录完整链路（Trace / Span / Generation）",
                "description": "把一次用户问答的全过程像行车记录仪一样记下来：外层是 `Trace`，里面的检索/处理步骤是 `Span`，真正调大模型的那一步是 `Generation`。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["trace", "创建链路 Trace"],
                    ["span", "串联多步子过程 Span"],
                    ["generation", "记录大模型调用 Generation"],
                ],
            },
            {
                "id": "score",
                "name": "给回答打分与记录瞬时事件",
                "description": "给某次问答挂上人工点赞或自动评测分数（`Score`），以及记录“触发了某个工具/命中缓存”这类瞬时事件（`Event`）。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["score", "给链路打质量分"],
                    ["event", "记录瞬时事件"],
                ],
            },
            {
                "id": "flush",
                "name": "数据刷盘防丢失与 @observe 装饰器",
                "description": "搞懂短生命周期脚本为什么必须在退出前调 `flush()`，以及如何用 `@observe` 一行装饰器自动追踪普通函数。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["flush", "flush 刷新缓冲防丢数据"],
                    ["ctx", "@observe 装饰器追踪"],
                ],
            },
            {
                "id": "common",
                "name": "密钥检测与 Mock 离线模式切换",
                "description": "自动检测环境变量是否配好 Langfuse 公私钥：有密钥上报云端/自建服务，无密钥平滑切到本地 Mock 方便开发调试。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["env", "自动识别外部/Mock 模式"],
                ],
            },
        ],
        "cases": {
            "env-resolve-mode": {
                "title": "自动检测 Langfuse 密钥：有 Key 连真实服务，没 Key 无缝切本地 Mock",
                "goal": "开发和测试环境往往不想把脏调试数据一股脑推到线上 Langfuse 看板，或者新同事本地还没配密钥。用统一的 `make_client()` 检查 `LANGFUSE_PUBLIC_KEY` 和 `LANGFUSE_SECRET_KEY`，有就走外部真服务，没有就平滑退到本地 Mock 客户端。",
                "result_summary": "打印密钥探测状态与最终解析出的运行模式（`mock` 或 `external`）及客户端类名，确保零密钥环境也能顺畅跑通。",
                "explain": [
                    {
                        "target": "LANGFUSE_PUBLIC_KEY + LANGFUSE_SECRET_KEY 双密钥约定",
                        "text": "Langfuse 采用公钥 + 私钥成对鉴权（自建部署时还需加 `LANGFUSE_HOST`）；只有两把钥匙齐全才走真实上报，缺任何一把都自动退回离线模式。",
                    },
                    {
                        "target": "为什么要在业务代码里封装一层模式切换？",
                        "text": "本地单测和 CI 跑自动化时通常没有外网或监控密钥，封装一层切换机制能让同一套观测代码在离线、测试、生产三套环境零报错运行。",
                    },
                    {
                        "target": "明确打印当前 mode 防止“以为上报了其实没上报”",
                        "text": "启动时直接打出来当前是 `mock` 还是 `external`，排查“看板怎么没数据”时一眼就能看出是不是忘配环境变量。",
                    },
                ],
                "modify": [
                    {
                        "change": "接入公司自己私有化部署的 Langfuse 服务器",
                        "how": "除了公私钥，额外配置 `export LANGFUSE_HOST=https://langfuse.your-company.com` 即可指向内网看板。",
                    },
                    {
                        "change": "在真实 SDK 里一键临时关闭上报（不改业务代码）",
                        "how": "官方 SDK 支持设置 `export LANGFUSE_ENABLED=false`，打开后所有追踪调用自动变成空操作。",
                    },
                ],
                "limits": "本机默认未配置 Langfuse 密钥时会走本地 Mock 模式，只在内存里验证结构，不会真正把数据发送到云端看板。",
            },
            "create-trace-span": {
                "title": "创建一条 Trace 和子步骤 Span，把一次 RAG 检索的输入输出记清楚",
                "goal": "用户反映“刚才问答特别慢还不准”，但你日志里只有一堆散乱的 `print` 根本对不上号？在 Langfuse 里给整次请求建一条 `Trace`（如 `rag-query`），再给里面的向量检索步骤开一个 `Span`（如 `retrieve`），输入、输出和耗时自动串联成时间轴。",
                "result_summary": "创建 `rag-query` Trace 及其子 `retrieve` Span，记录输入 `{'q': '巴黎'}` 与输出 `{'docs': 2}` 并完成 `flush`，断言观测记录非空。",
                "explain": [
                    {
                        "target": "Trace（整次请求）vs Span（其中一个耗时步骤）",
                        "text": "把一次用户提问看成一趟快递：`Trace` 是整张运单，`Span` 是其中的每一个中转站（检索、重排、后处理），每个 Span 都有开始和结束时间。",
                    },
                    {
                        "target": "tr.span(name=..., input=...) + sp.end(output=...)",
                        "text": "开始干活前记下入参 `input`，干完活调用 `sp.end(output=...)` 自动封口并计算该步骤耗时，看板上直接画出瀑布耗时图。",
                    },
                    {
                        "target": "兼容 Langfuse SDK v2 与 v3",
                        "text": "案例里同时照顾了 Mock 模式与真实 SDK（`@observe` / `start_as_current_span`）的差异，迁移到真实环境时平滑衔接。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 Trace 上挂上 `user_id` 和 `session_id`，按用户回看多轮聊天",
                        "how": "建 Trace 时传 `client.trace(name='rag-query', user_id='u_1024', session_id='sess_99', tags=['prod'])`。",
                    },
                    {
                        "change": "记录步骤里抛出的异常级别和报错信息",
                        "how": "在 `except Exception as e:` 里调用 `sp.end(level='ERROR', status_message=str(e))`，看板里会自动标红高亮故障步骤。",
                    },
                ],
                "limits": "Langfuse Python SDK v2（`client.trace()`）与 v3（基于 OpenTelemetry 的 `start_as_current_span`）接口有较大变化，真实项目请以你安装的 SDK 大版本官方文档为准。",
            },
            "log-generation": {
                "title": "记录大模型调用（Generation）：把模型名、Prompt、回复与 Token 用量全存档",
                "goal": "光记普通 `Span` 只能看耗时，算不出这次调用花了多少钱！专门针对大模型调用的 `Generation` 节点除了记录输入消息和回复，还会记录 `model` 名称和 `usage`（输入/输出 Token 数），Langfuse 看板能据此自动帮你算每一笔账单成本。",
                "result_summary": "在 `chat` Trace 下创建 `generation` 类型记录（`model='mock-mini'`、对话 `input`、`usage`、输出 `'hello'`），断言观测列表中包含 `generation` 类型。",
                "explain": [
                    {
                        "target": "为什么大模型调用要用 generation() 而不是普通 span()？",
                        "text": "`Generation` 是专为 LLM 设计的特化 Span：只有记成 `Generation`，看板才会展示对话气泡视图、按模型单价自动折算美元费用，并统计首字延迟（TTFT）。",
                    },
                    {
                        "target": "model + input + output + usage 四要素",
                        "text": "`input` 直接存标准的 `messages` 列表，`usage` 传入 `{'input': prompt_tokens, 'output': completion_tokens}`，事后回放和成本对账全靠这四项。",
                    },
                    {
                        "target": "gen.end(output=...) 结束并落账",
                        "text": "大模型吐完结果后调用 `end()` 填入最终回复和真实 Token 用量，结束时刻自动记录为延迟终点。",
                    },
                ],
                "modify": [
                    {
                        "change": "把 OpenAI SDK 自动接入 Langfuse，连手动写 `generation()` 都省了",
                        "how": "直接把 `from openai import OpenAI` 替换成 `from langfuse.openai import OpenAI`，所有对话调用都会自动记录模型、Prompt 和精确 Token 账单。",
                    },
                    {
                        "change": "记录模型推理参数（如 temperature、max_tokens）方便复现",
                        "how": "在 `tr.generation(...)` 里多传 `model_parameters={'temperature': 0.2, 'max_tokens': 512}`。",
                    },
                ],
                "limits": "在本地 Mock 模式下仅在内存中记录并打印 JSON 结构，不会真正上传到 Langfuse 云端；真实使用时建议核对模型名与看板价格表一致，否则成本列会显示为空。",
            },
            "nested-spans-mock": {
                "title": "把整条 RAG 流水线（检索 → 生成）按顺序串联进同一条 Trace",
                "goal": "真实的 AI 应用从来不是孤零零一次模型调用，而是“先检索 3 篇文档 → 再喂给大模型生成答案”的多步流水线。把 `retrieve`（Span）和 `answer`（Generation）挂在同一个 `pipeline` Trace 下面，就能在一张时间轴里完整看清上下游因果。",
                "result_summary": "在同一条 `pipeline` Trace 下依次记录 `retrieve`（Span）与 `answer`（Generation），断言两个观测节点按先后顺序完整落录。",
                "explain": [
                    {
                        "target": "同一 Trace 串联多类 Observation",
                        "text": "一个 `Trace` 底下可以混挂任意多个普通 `Span`（检索、重排、调数据库）和 `Generation`（调大模型），共享同一个 Trace ID。",
                    },
                    {
                        "target": "一眼定位“是检索没找对，还是模型答歪了”",
                        "text": "打开这条 Trace，先看 `retrieve` 吐出来的文档对不对，再看 `answer` 拿这些文档写了什么——排查 RAG 坏案例的效率比翻文本日志高十倍。",
                    },
                    {
                        "target": "用确定性 Mock 验证链路结构完整性",
                        "text": "哪怕环境里配了密钥，本案例也刻意使用 Mock 客户端确保节点顺序与结构断言 100% 可重复，演示如何为观测代码写单元测试。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 `retrieve` 下面再嵌套一层子 Span（比如先向量召回再精排）",
                        "how": "在真实 SDK 里用 `retrieve.span(name='rerank')`（或嵌套 `@observe` 函数），看板上就会渲染出缩进的树状瀑布图。",
                    },
                    {
                        "change": "把每一步的耗时占比汇总打印出来",
                        "how": "在真实看板里自动生成瀑布图；本地调试也可在 `metadata` 里顺手记下每步耗时毫秒数。",
                    },
                ],
                "limits": "为保证结构验证可重复，本案例即使在有密钥环境下也刻意演示 Mock 结构；在真实 SDK v3 中推荐使用上下文管理器（`with langfuse.start_as_current_span(...)`）来自动维护父子嵌套关系。",
            },
            "score-trace": {
                "title": "给某次 Trace 挂上质量评分（Score）：接入用户点赞或自动评测分",
                "goal": "记下几万条大模型对话只是第一步，怎么从中快速筛出“答得特别好”和“被用户点踩”的对话？用 `tr.score(name='correctness', value=0.9, comment='人工')` 给 Trace 打上数值、布尔或分类标签分，看板上立刻就能按分数筛选和画质量趋势图。",
                "result_summary": "给 `eval` Trace 写入 `correctness=0.9` 评分与中文备注并 `flush`，断言记录的 `scores` 中包含 `0.9`。",
                "explain": [
                    {
                        "target": "tr.score(name=..., value=..., comment=...)",
                        "text": "`name` 是指标名（如 `correctness`、`user_feedback`），`value` 可以是 0～1 小数或 0/1 点赞点踩，`comment` 放人工批注或自动裁判的打分理由。",
                    },
                    {
                        "target": "一条 Trace 可以同时挂多个维度的分数",
                        "text": "比如既挂前端用户点的赞（`thumbs_up=1`），又挂后台异步跑完的 `hallucination=0.05`，把线上反馈和离线评测打通在同一张表里。",
                    },
                    {
                        "target": "支持事后异步补打分",
                        "text": "用户往往看完回答 30 秒后才点“赞/踩”；只要前端保留了当时的 `trace_id`，随时可以调 `client.score(trace_id=..., ...)` 事后把分数补挂上去。",
                    },
                ],
                "modify": [
                    {
                        "change": "接入前端“点赞/点踩”按钮",
                        "how": "问答接口把 `trace_id` 一并返回给前端；用户点踩时前端回调 `/feedback`，后端执行 `langfuse.score(trace_id=tid, name='user-feedback', value=0, comment=reason)`。",
                    },
                    {
                        "change": "打分类标签分（如 `'pass'` / `'fail'`）而不是数字",
                        "how": "在真实 SDK 中传入 `data_type='CATEGORICAL'` 和字符串 `value='pass'`，方便按类别做饼图统计。",
                    },
                ],
                "limits": "真实 SDK 中通过客户端直接打分通常要求提供有效的 `trace_id`（且不同 SDK 版本 `tr.score` 与 `client.score` 的签名略有差异），上线前请以当前安装版本的接口为准。",
            },
            "event-and-metadata": {
                "title": "用 Event 记录瞬时关键事件（如命中缓存、触发工具、用户中断）",
                "goal": "不是所有事情都有“开始到结束的持续时间”——比如“缓存命中了”、“触发了一次工具调用”、“安全护栏拦截了敏感词”。这类瞬间发生的里程碑适合用 `tr.event(...)` 记录，并把上下文细节放进 `metadata`。",
                "result_summary": "在 `tools` Trace 下成功记录 `tool_call` 事件（含 `input={'name': 'search'}` 与 `metadata={'ok': True}`），断言 `events` 非空。",
                "explain": [
                    {
                        "target": "Event vs Span 的本质区别",
                        "text": "`Span` 是一段时间区间（有开始和结束，用来算耗时）；`Event` 是时间轴上的一个**瞬间打点**（不需要调 `.end()`），专门记发生了什么事。",
                    },
                    {
                        "target": "input + metadata 记录现场快照",
                        "text": "把触发的工具名、参数放进 `input`，把执行状态、命中策略等附加信息放进 `metadata`，事后排查“为什么走了这条分支”一目了然。",
                    },
                    {
                        "target": "特别适合给 Agent 决策节点打标",
                        "text": "比如记录 `cache_hit`、`fallback_triggered`、`guardrail_blocked`，在看板里按事件名一搜就能统计降级和拦截频率。",
                    },
                ],
                "modify": [
                    {
                        "change": "记录安全护栏拦截事件并标红",
                        "how": "调用 `tr.event(name='guardrail_blocked', level='WARNING', input=user_msg, metadata={'rule': 'pii_phone'})`。",
                    },
                    {
                        "change": "记录 RAG 缓存命中事件，统计省了多少次模型调用",
                        "how": "命中缓存直接返回前补一句 `tr.event(name='semantic_cache_hit', metadata={'similarity': 0.96})`。",
                    },
                ],
                "limits": "`Event` 没有持续时间区间，因此不会在瀑布图里显示耗时条；如果你需要统计某一步花了多少毫秒，请改用 `Span` 或 `Generation`。",
            },
            "flush-shutdown": {
                "title": "脚本退出前必须调 flush()：把内存缓冲里的追踪数据真正发出去",
                "goal": "很多新手跑完一个命令行脚本或 Serverless 云函数后，打开 Langfuse 看板发现一条记录都没有——不是代码写错了，而是 SDK 为了不拖慢主流程，默认先把追踪数据攒在后台队列里异步批量发！进程一退出队列全丢，必须显式调 `flush()` 刷出缓冲。",
                "result_summary": "记录 Trace 后调用 `client.flush()`（外部模式下并调用 `shutdown()`），验证缓冲已成功刷出无遗漏。",
                "explain": [
                    {
                        "target": "为什么 Langfuse SDK 默认异步批量上报？",
                        "text": "如果每次写一条 `Span` 都要同步等一次 HTTP 请求，你的 AI 接口会变慢好几百毫秒；后台线程攒批发送能把业务延迟影响降到几乎为零。",
                    },
                    {
                        "target": "短脚本 / CLI / Lambda 退出前必调 client.flush()",
                        "text": "`flush()` 会阻塞等待后台队列里所有待发事件全部发送完毕，防止脚本一结束进程被杀、最后几条追踪人间蒸发。",
                    },
                    {
                        "target": "优雅停机时调用 client.shutdown()",
                        "text": "在 Web 服务（FastAPI）关闭钩子或批处理任务彻底结束时调用 `shutdown()`，既会刷完剩余数据，也会干净关闭后台工作线程。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 CLI 脚本里用 `try ... finally: client.flush()` 兜底",
                        "how": "把主逻辑包在 `try` 里，无论中途是正常结束还是抛异常崩溃，`finally` 里的 `client.flush()` 都能把报错前的现场发出去。",
                    },
                    {
                        "change": "在 FastAPI 的 lifespan 关闭阶段统一做优雅停机",
                        "how": "在 `yield` 之后的停机代码里调用 `langfuse.flush(); langfuse.shutdown()`，无需在每次 HTTP 请求末尾都阻塞 `flush()`。",
                    },
                ],
                "limits": "忘记在短生命周期脚本里调 `flush()` 是造成“数据丢失/看板空白”的头号原因；反过来，在高并发 Web 服务里不要在每次请求内频繁同步 `flush()`，以免抵消后台异步批发的吞吐优势。",
            },
            "observe-decorator-or-mock": {
                "title": "用 @observe() 装饰器零侵入追踪普通函数，无密钥时平滑降级",
                "goal": "如果每个业务函数里都要手动写 `tr.span(...)` 和 `sp.end(...)`，业务代码很快就会被监控代码淹没。Langfuse 提供 `@observe()` 装饰器：往函数头上一贴，自动把入参、返回值、耗时和嵌套调用全记下来；本案例也演示无密钥时的 Mock 降级写法。",
                "result_summary": "有密钥且未强制 Mock 时通过 `@observe(name='add')` 追踪函数并输出 `sum=5`；无密钥时自动走等价 Mock 包装并打印追踪结构。",
                "explain": [
                    {
                        "target": "@observe(name='add') 一行接管入参、出参与耗时",
                        "text": "不用改函数体内的任何一行代码：函数调用时的参数自动成为 `input`，返回值自动成为 `output`，连嵌套调用的另一个 `@observe` 函数也会自动变成子 Span！",
                    },
                    {
                        "target": "自动捕获异常并标红，不吞掉业务错误",
                        "text": "被装饰的函数如果中途抛错，`@observe` 会把异常堆栈记录到 Span 里然后原样继续抛出，不影响你原本的错误处理逻辑。",
                    },
                    {
                        "target": "支持 LANGFUSE_FORCE_MOCK 随时切回本地测试",
                        "text": "通过环境变量开关，哪怕本机配了密钥，跑单测时也可以强制走 Mock，避免测试垃圾数据污染真实看板。",
                    },
                ],
                "modify": [
                    {
                        "change": "把一个调用大模型的函数标记为 `generation` 而不是普通 `span`",
                        "how": "在装饰器里传 `@observe(as_type='generation')`，看板就会把它按大模型调用节点展示。",
                    },
                    {
                        "change": "嵌套追踪一整条 RAG 函数链",
                        "how": "给外层 `def answer(q)`、内层 `def retrieve(q)` 和 `def call_llm(ctx, q)` 都贴上 `@observe()`，调用 `answer()` 自动生成完整的三层调用树。",
                    },
                ],
                "limits": "`@observe` 装饰器的导入路径（如 `langfuse.decorators.observe` vs `langfuse.observe`）和参数签名随 SDK v2/v3 升级有所变化，迁移环境时请对照当前安装版本的文档。",
            },
        },
    },
    "eval-observability/mlflow": {
        "taxonomy": [
            {
                "id": "tracking",
                "name": "实验记录基础（存储路径、运行与指标）",
                "description": "不用搭复杂服务器，直接用本地文件夹做实验记录本：指定存储位置、开启一次实验运行（Run）、记下超参数、指标和分类标签。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["uri", "本地文件存储路径"],
                    ["run", "打标签与结束 Run"],
                    ["params", "记录参数与指标"],
                ],
            },
            {
                "id": "artifacts",
                "name": "归档实验产物与一键自动记录模型",
                "description": "把某次实验用到的文本说明、Prompt 配置字典（JSON）打包存成产物（Artifact），以及用 `autolog` 一行自动记录 scikit-learn 训练指标。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["files", "保存文本与配置产物"],
                    ["model", "sklearn 一键自动记录"],
                ],
            },
            {
                "id": "query",
                "name": "按指标排序检索历史最优实验",
                "description": "跑了几十次调参实验后，不再翻 Excel：直接用 `search_runs` 按准确率降序一键捞出冠军实验。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["search", "搜索与排序最优 Run"],
                ],
            },
            {
                "id": "nested",
                "name": "父子嵌套 Run 管理网格调参",
                "description": "做超参数网格搜索或交叉验证时，把多组尝试归拢到同一个父 Run 下面，让实验看板整洁不刷屏。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["child", "父子嵌套超参实验"],
                ],
            },
        ],
        "cases": {
            "tracking-uri-file-store": {
                "title": "免搭服务器：配置本地文件夹（file store）作为 MLflow 实验记录库",
                "goal": "刚上手 MLflow 时，完全不需要先装数据库或起远程服务器。只要把 Tracking URI 指向本地一个 `file:///...` 文件夹（MLflow 3 需配合 `MLFLOW_ALLOW_FILE_STORE=true`），所有实验参数、指标和文件都会整整齐齐存在本机磁盘里。",
                "result_summary": "成功配置本地 `file:` Tracking URI 与目录，断言 `mlflow.get_tracking_uri()` 以 `file:` 开头且存储目录就绪。",
                "explain": [
                    {
                        "target": "Tracking URI 决定了实验数据存在哪",
                        "text": "它可以是本地文件夹（`file:///...`）、本地 SQLite 数据库（`sqlite:///mlflow.db`），也可以是团队共享的远程 HTTP 服务；代码里其他 `log_*` 调用全都不受影响。",
                    },
                    {
                        "target": "MLFLOW_ALLOW_FILE_STORE=true（MLflow 3 兼容要点）",
                        "text": "MLflow 3 起默认更推荐数据库后端，显式开启此环境变量才能继续无障碍使用纯本地文件夹存储，避免版本升级后突然报权限/弃用错。",
                    },
                    {
                        "target": "STORE_DIR.exists() 确保存储底座可写",
                        "text": "把所有样例实验集中落到项目内的 `fixtures/mlruns`，既不会污染系统主目录，跑完也能随时清空重来。",
                    },
                ],
                "modify": [
                    {
                        "change": "切换到单文件 SQLite 后端（查询更快、也免搭服务器）",
                        "how": "调用 `mlflow.set_tracking_uri('sqlite:///mlflow.db')`，本地单机就能支持更快的实验搜索与模型注册表。",
                    },
                    {
                        "change": "切到团队共用的远程 MLflow Tracking Server",
                        "how": "只需设置环境变量 `export MLFLOW_TRACKING_URI=http://mlflow.internal:5000`，业务训练脚本一行都不用改。",
                    },
                ],
                "limits": "本案例仅演示配置本地存储路径，不会自动启动 `mlflow ui` 网页看板；如需可视化浏览，可在终端手动运行 `mlflow ui --backend-store-uri <你的路径>`。",
            },
            "start-run-log-params": {
                "title": "开启一次实验 Run，把超参数（param）和评估指标（metric）完整记下来",
                "goal": "调模型或调 Prompt 最痛苦的事，就是上周跑出一个 0.91 的好结果，今天却忘了当时学习率和 batch size 设的是多少。用 `with mlflow.start_run():` 包住实验，随手 `log_param` 和 `log_metric`，每一次尝试都永久留档。",
                "result_summary": "创建 `log-params` Run，成功写入 `lr=0.01`、`batch=32` 与 `loss=0.42`、`acc=0.91 (step=1)`，并通过 `get_run` 读回校验一致。",
                "explain": [
                    {
                        "target": "param（实验配置，不变）vs metric（实验结果，可随步数变化）",
                        "text": "`log_param` 记的是你设定的超参数（学习率、模型名、温度，一次 Run 内固定不变）；`log_metric` 记的是跑出来的数字结果（loss、准确率），支持传 `step=` 画训练曲线。",
                    },
                    {
                        "target": "with mlflow.start_run(run_name=...) 上下文管理器",
                        "text": "用 `with` 块开启 Run 最稳妥：代码块正常跑完自动标记为 `FINISHED`，中途报错崩溃自动标记为 `FAILED`，绝不会留下僵尸 Run。",
                    },
                    {
                        "target": "mlflow.get_run(run_id).data 随时回读核验",
                        "text": "每个 Run 都会分配唯一 `run_id`，后续任何脚本都能凭它把当时存进去的参数和指标原样读回来。",
                    },
                ],
                "modify": [
                    {
                        "change": "一次性批量写入整套超参数字典，省得写十行 `log_param`",
                        "how": "直接调用 `mlflow.log_params({'lr': 0.01, 'batch': 32, 'epochs': 10})` 和 `mlflow.log_metrics({'loss': 0.42, 'acc': 0.91})`。",
                    },
                    {
                        "change": "在训练循环里每个 Epoch 记录一次曲线点",
                        "how": "在 `for epoch in range(1, 11):` 循环里调用 `mlflow.log_metric('val_acc', acc, step=epoch)`，看板会自动画出折线图。",
                    },
                ],
                "limits": "`metric` 指标名请只用字母、数字、下划线或连字符，不要包含空格或特殊符号（否则在 `search_runs` 过滤语句里容易出错）；另外同一个 `param` 键在一次 Run 里不能被修改成不同值。",
            },
            "tags-and-end-run": {
                "title": "给实验 Run 打业务标签（stage/owner）并优雅结束，方便团队筛选",
                "goal": "团队多人共用一个实验看板时，满屏的 Run 根本分不清哪条是自己跑的、哪条只是开发调试、哪条准备上线。用 `mlflow.set_tags({'stage': 'dev', 'owner': 'gallery'})` 给 Run 贴上自由标签，筛选和归档瞬间清爽。",
                "result_summary": "为 `tags` Run 写入 `stage='dev'` 和 `owner='gallery'` 标签并正常退出 `with` 块，通过 `MlflowClient` 读回断言 `tags['stage'] == 'dev'`。",
                "explain": [
                    {
                        "target": "tags（标签）vs params（参数）的用法分工",
                        "text": "`params` 专放影响实验结果的算法配置（且写入后不可改）；`tags` 放管理类元数据（如负责人、阶段、Git 分支、备注），实验结束后也随时可以修改补充。",
                    },
                    {
                        "target": "退出 with 块自动完成 end_run()",
                        "text": "离开 `with mlflow.start_run():` 时会自动调用 `mlflow.end_run()` 写下结束时间戳并关闭当前活跃 Run。",
                    },
                    {
                        "target": "MlflowClient().get_run(rid).data.tags 读取标签",
                        "text": "通过 `MlflowClient` 可以在 Run 已经结束后随时查询（甚至事后用 `client.set_tag` 把 `stage` 从 `dev` 改成 `prod`）。",
                    },
                ],
                "modify": [
                    {
                        "change": "自动把当前 Git Commit 号打成标签，保证任何实验都能 100% 回到当时的代码",
                        "how": "用 `subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD']).decode().strip()` 获取提交号，写入 `mlflow.set_tag('git_sha', sha)`。",
                    },
                    {
                        "change": "用标签精准筛出自己负责的开发实验",
                        "how": "在 `search_runs` 里传 `filter_string=\"tags.owner = 'gallery' AND tags.stage = 'dev'\"`。",
                    },
                ],
                "limits": "以 `mlflow.` 开头的标签键（如 `mlflow.runName`、`mlflow.source.name`）属于 MLflow 系统保留标签，切勿随意覆盖，以免破坏 UI 展示。",
            },
            "log-artifact-text": {
                "title": "用 log_artifact() 把任意本地文件（报告、日志、图片）挂进实验产物库",
                "goal": "除了冷冰冰的数字指标，一次实验往往还会产出混淆矩阵图、错误案例列表或运行日志。用 `mlflow.log_artifact(file_path, artifact_path='notes')` 把这些文件随手挂在当前 Run 下面，以后点开这条 Run 就能直接下载核对。",
                "result_summary": "将本地 `tmp_note.txt` 上传到当前 Run 的 `notes/` 产物目录，并通过 `list_artifacts` 验证文件已在产物列表中可见。",
                "explain": [
                    {
                        "target": "log_artifact(local_path, artifact_path='notes')",
                        "text": "把本地任意文件（文本、PNG 图表、CSV、权重文件）原样拷贝/上传到当前 Run 专属的产物目录中；`artifact_path` 用来在里面建子文件夹分类存放。",
                    },
                    {
                        "target": "mlflow.artifacts.list_artifacts(...) 核验归档结果",
                        "text": "传入 `run_id` 和子路径即可列出已经成功存档的产物文件清单，确认没有漏传。",
                    },
                    {
                        "target": "让“指标数字”和“现场证据”绑定在一起",
                        "text": "把错题 CSV、可视化图表和当次指标绑在同一个 `run_id` 下，几个月后复盘再也不会出现“有分数但找不到当时图和日志”的窘境。",
                    },
                ],
                "modify": [
                    {
                        "change": "一次性把整个输出文件夹里的所有图表和报告打包归档",
                        "how": "把 `log_artifact` 换成 `mlflow.log_artifacts('output_dir/', artifact_path='reports')`（注意多了复数 `s`）。",
                    },
                    {
                        "change": "把历史某次 Run 里存的产物文件下载回本地继续分析",
                        "how": "调用 `local_path = mlflow.artifacts.download_artifacts(run_id=rid, artifact_path='notes/tmp_note.txt')`。",
                    },
                ],
                "limits": "本地 file store 会直接把产物文件完整拷贝一份存进 `mlruns` 目录，如果频繁上传几百 MB 的大数据集或大模型权重，本地磁盘很快会被撑爆。",
            },
            "log-dict-as-json-artifact": {
                "title": "用 log_dict() 直接把 Prompt 模板或配置字典存成 JSON 产物（不用先写临时文件）",
                "goal": "做大模型应用调优时，最想留档的往往是当次用的 Prompt 模板、温度参数、模型配置字典。不用先自己手动写一个临时 `.json` 文件再上传，直接 `mlflow.log_dict(cfg, 'config.json')`，一行就把内存字典直接归档成漂亮的 JSON 产物！",
                "result_summary": "在 `dict-json` Run 中将 `{'prompt': '你好', 'temp': 0.2}` 直接落盘为 `config.json` 产物，并在 `list_artifacts` 中验证存在。",
                "explain": [
                    {
                        "target": "mlflow.log_dict(dictionary, 'config.json') 零临时文件",
                        "text": "直接接收内存里的 Python 字典，按文件名后缀自动序列化成 JSON（如果是 `.yaml`/`.yml` 后缀则自动存成 YAML），省去手动创建和清理临时文件的麻烦。",
                    },
                    {
                        "target": "突破 log_param 的字符长度限制",
                        "text": "`log_param` 对长字符串（如几千字的 System Prompt）有长度上限且看板里不好看；把完整 Prompt 和复杂嵌套配置用 `log_dict` 存成 `config.json` 最清爽。",
                    },
                    {
                        "target": "支持直接带子路径命名",
                        "text": "传 `'prompts/v2_config.json'` 会自动在产物目录里建好 `prompts/` 文件夹并存放文件。",
                    },
                ],
                "modify": [
                    {
                        "change": "把一大段纯文本 Prompt 或 Markdown 报告直接存成产物（同样免建临时文件）",
                        "how": "使用同系列的 `mlflow.log_text(prompt_str, 'prompts/system.txt')` 一行搞定。",
                    },
                    {
                        "change": "事后直接把存档的 `config.json` 读回成 Python 字典复现实验",
                        "how": "调用 `cfg = mlflow.artifacts.load_dict(f'runs:/{run_id}/config.json')`。",
                    },
                ],
                "limits": "传入 `log_dict` 的字典所有键值必须能被标准 JSON（或 YAML）序列化；如果里面混入了 `Path`、`datetime` 或自定义类实例，请先转成字符串或普通基础类型。",
            },
            "sklearn-autolog-tiny": {
                "title": "开启 mlflow.sklearn.autolog()：一行代码自动记完模型训练全部参数和指标",
                "goal": "用 `scikit-learn` 训练模型时，手动把每个超参数和训练集/测试集分数一条条 `log_param`、`log_metric` 太繁琐了。在训练前加一句 `mlflow.sklearn.autolog(log_models=False)`，调用 `clf.fit()` 的瞬间 MLflow 自动帮你把参数、分数和指标全记齐！",
                "result_summary": "在鸢尾花（Iris）数据集上训练 `LogisticRegression` 并开启 `autolog(log_models=False)`，自动记录完整训练参数与指标，验证测试集得分 > 0.8。",
                "explain": [
                    {
                        "target": "mlflow.sklearn.autolog(log_models=False) 无感接管",
                        "text": "它会在后台给 `sklearn` 的 `fit()` 挂上钩子：你照常写 `clf.fit(Xtr, ytr)`，超参数（如 `C`、`max_iter`）、训练准确率、F1、精确率全会自动写进当前 Run。",
                    },
                    {
                        "target": "log_models=False 轻量提速技巧",
                        "text": "关闭自动序列化保存整个模型文件后，既能享受全自动指标记录，又能避免每次小实验都往磁盘塞一堆模型文件和环境依赖清单，跑得飞快。",
                    },
                    {
                        "target": "不仅支持 sklearn，生态框架几乎全覆盖",
                        "text": "同样的 `autolog()` 思路还原生支持 PyTorch Lightning、XGBoost、LightGBM、Keras 等主流机器学习框架。",
                    },
                ],
                "modify": [
                    {
                        "change": "需要把训练好的最优模型一起存档供线上推理加载",
                        "how": "把 `log_models=False` 改回默认的 `log_models=True`（或只在最终冠军 Run 里手动调用 `mlflow.sklearn.log_model(clf, 'model')`）。",
                    },
                    {
                        "change": "在 `autolog` 之外顺手补记你自己的自定义业务测试指标",
                        "how": "在同一个 `with mlflow.start_run():` 块里，等 `fit()` 跑完再补一句 `mlflow.log_metric('test_acc', test_score)` 即可，自动与手动记录完美共存。",
                    },
                ],
                "limits": "需要环境中已安装 `scikit-learn`；本案例刻意关闭了 `log_models` 以加快本地演示速度并节省磁盘，如需部署模型文件请开启它或显式调用 `log_model`。",
            },
            "search-runs-by-metric": {
                "title": "用 search_runs() 按指标降序排列历史实验，一行捞出冠军 Run",
                "goal": "做完 20 轮实验后，想让自动化脚本直接挑出准确率最高的那一次并把它的超参数打印出来？`mlflow.search_runs()` 直接返回一个 Pandas DataFrame，支持 SQL 风格过滤条件和 `order_by=['metrics.acc DESC']` 排序。",
                "result_summary": "在 `gallery-mlflow-search` 实验中写入 3 条不同 `acc` 的 Run，按 `metrics.acc DESC` 查询前 3 名，断言榜首 `acc ≥ 0.9`。",
                "explain": [
                    {
                        "target": "mlflow.search_runs(experiment_ids=[...], order_by=[...])",
                        "text": "返回值是一张熟悉的 Pandas 表格，包含 `run_id`、`status`、`metrics.xxx`、`params.xxx`、`tags.xxx` 等所有列，后续画对比图或挑冠军极其顺手。",
                    },
                    {
                        "target": "order_by=['metrics.acc DESC'] 降序排冠军",
                        "text": "用 `DESC` 让高分排在最前面（如果是 `loss` 越小越好就用 `ASC`），配合 `max_results=3` 只捞前几名，大实验库下查询飞快。",
                    },
                    {
                        "target": "按 experiment 隔离不同项目的实验",
                        "text": "先用 `get_experiment_by_name` 拿到目标实验 ID 再查，不会把别的项目里的同名指标混在一起排。",
                    },
                ],
                "modify": [
                    {
                        "change": "加上过滤条件：只看准确率高于 0.85 且状态成功的实验",
                        "how": "传入 `filter_string=\"metrics.acc > 0.85 AND attributes.status = 'FINISHED'\"`。",
                    },
                    {
                        "change": "不依赖 Pandas，直接拿原生 Python 对象列表",
                        "how": "传 `output_format='list'`，会返回 `Run` 对象列表，适合没装 Pandas 的轻量脚本。",
                    },
                ],
                "limits": "默认返回格式依赖环境中已安装 `pandas`；此外如果实验名下一次 Run 也没写入某项指标，该行对应的 `metrics.xxx` 列会是 `NaN`。",
            },
            "nested-child-runs": {
                "title": "用父子嵌套 Run（nested=True）把一组超参网格搜索整整齐齐归成一叠",
                "goal": "跑一次学习率网格搜索（试 0.1、0.01、0.001）或者 5 折交叉验证时，如果每组都平铺成顶层 Run，看板很快就会被几百行杂乱记录淹没。开一个父 Run，里面用 `nested=True` 开子 Run，看板里自动折叠成可展开的树形分组！",
                "result_summary": "在 `parent` Run 下以 `nested=True` 创建 2 个不同学习率（`0.1`、`0.01`）的子 Run 并分别记录指标，断言子 Run 数量为 `2`。",
                "explain": [
                    {
                        "target": "mlflow.start_run(run_name=..., nested=True)",
                        "text": "在已有活跃父 Run 的 `with` 块内部，加上 `nested=True` 开启子 Run；MLflow 会自动给子 Run 打上 `mlflow.parentRunId` 标签建立父子关联。",
                    },
                    {
                        "target": "父 Run 放汇总信息，子 Run 放单次尝试明细",
                        "text": "外层父 Run 记录本次扫描的名称（如 `grid='lr'`）和最终最优分，每个子 Run 记录具体的 `lr` 和当次 `score`，层次分明。",
                    },
                    {
                        "target": "为什么必须传 nested=True？",
                        "text": "如果不传 `nested=True`，在父 Run 还没结束时直接再次调用 `start_run()` 会立刻报错（防止误操作嵌套）。",
                    },
                ],
                "modify": [
                    {
                        "change": "所有子 Run 跑完后，把最优子 Run 的得分同步记到父 Run 上",
                        "how": "在 `for` 循环外维护 `best_score = max(...)`，等循环结束（回到父 Run 上下文）后调用 `mlflow.log_metric('best_score', best_score)`。",
                    },
                    {
                        "change": "通过 `search_runs` 一次性查出某个父 Run 底下的全部子 Run",
                        "how": "传入 `filter_string=f\"tags.mlflow.parentRunId = '{parent.info.run_id}'\"` 即可精准捞出该组所有子实验。",
                    },
                ],
                "limits": "务必用 `with` 语句管理父子 Run 的生命周期，不要在父 Run 内部提前手动调用 `mlflow.end_run()` 把父 Run 误关掉，否则后续子 Run 会脱离归属关系。",
            },
        },
    },
}


def main():
    py = sys.executable
    for rel_dir, spec in UPDATES.items():
        d = ROOT / rel_dir
        (d / "content/taxonomy.json").write_text(
            json.dumps(spec["taxonomy"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        updated = 0
        for cid, patch in spec["cases"].items():
            cf = d / "content/cases" / f"{cid}.json"
            obj = json.loads(cf.read_text(encoding="utf-8"))
            obj["title"] = patch["title"]
            obj["goal"] = patch["goal"]
            obj["result"]["summary"] = patch["result_summary"]
            obj["explain"] = patch["explain"]
            obj["modify"] = patch["modify"]
            obj["limits"] = patch["limits"]
            cf.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            updated += 1
        r = subprocess.run([py, "scripts/build_content.py"], cwd=d, capture_output=True, text=True)
        print(f"{rel_dir}: updated={updated}, rc={r.returncode}, {(r.stdout or r.stderr).strip()}")
        assert r.returncode == 0
    p2 = subprocess.run([py, "scripts/prepare_pages.py"], cwd=ROOT, capture_output=True, text=True)
    print("prepare_pages:", p2.returncode, (p2.stdout or p2.stderr).strip())
    assert p2.returncode == 0


if __name__ == "__main__":
    main()

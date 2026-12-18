#!/usr/bin/env python3
"""Apply Batch 1 Wave 1B (pydantic, httpx, pytest, playwright, streamlit) plain-language + P2 depth upgrades."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "data-validation/pydantic": {
        "taxonomy": [
            {
                "id": "define-parse",
                "name": "定义数据结构并自动校验解析",
                "description": "把原始字典、JSON 文本或任意类型转换成带类型检查的可靠 Python 对象。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["model", "基础数据模型"], ["adapter", "不建模型直接校验"], ["nested", "多层嵌套与通用包装"]]
            },
            {
                "id": "constrain",
                "name": "设置字段规则、自动清洗与报错转换",
                "description": "限制数值范围和文本格式，编写清洗/跨字段校验，并把报错转成前端友好的提示。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["field", "字段范围与格式限制"], ["custom", "自定义清洗与跨字段检查"], ["errors", "友好错误输出"]]
            },
            {
                "id": "variant",
                "name": "一个入口接收多种不同数据结构",
                "description": "当列表里混着多种事件类型时，按标签字段精准分流到对应模型。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [["union", "按标签分流（联合类型）"]]
            },
            {
                "id": "output",
                "name": "定制导出格式与生成接口规范",
                "description": "灵活控制导出字典/JSON 时保留哪些字段，或一键导出标准 JSON Schema。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["dump", "定制导出（序列化）"], ["schema", "导出 JSON Schema"]]
            },
            {
                "id": "behavior",
                "name": "收紧校验策略与读取环境变量",
                "description": "开启严格模式、禁止多余字段、锁定只读，或直接把环境变量读成配置对象。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["config", "模型严格模式配置"], ["env", "读取环境变量配置"]]
            }
        ],
        "cases": {
            "basic-model-parse-dict-json": {
                "title": "定义用户信息结构：自动把字典或 JSON 文本校验并转成可靠对象",
                "goal": "外部传进来的字典或 JSON 往往缺字段、类型混乱（比如年龄传成了字符串 `'42'`）。本案例用 Pydantic 的 `BaseModel` 声明一份“数据规格说明书”，既能自动把合法字符串转成整数，也能在遇到脏数据时立刻抛出清晰的校验错误。",
                "result_summary": "成功得到类型已自动转好的 User 实例（`'42'` 自动转为整数 `42`），而非法输入会被精准拦截并抛出 `ValidationError`。",
                "explain": [
                    {"target": "BaseModel", "text": "Pydantic 的核心基类：只要用普通 Python 类型注解写出字段名和类型，它就自动生成校验逻辑；没写默认值的字段默认必填。"},
                    {"target": "model_validate / model_validate_json", "text": "前者用来校验 Python 字典，后者直接吃 JSON 字符串一步解析加校验，速度更快。"},
                    {"target": "宽松自动转换（lax 模式）", "text": "默认情况下 Pydantic 会做安全的自动转型（如 `'42' → 42`）；如果业务要求零容忍，可开启 `strict=True`。"}
                ],
                "modify": [
                    {"change": "套用到自己的业务数据（如商品或文章）", "how": "直接替换 `User` 里的字段名和类型注解（如 `price: float`、`tags: list[str] = []`）。"},
                    {"change": "给列表/字典字段加安全默认值", "how": "用 `Field(default_factory=list)` 生成每个实例独立的新列表，避免多个对象误共享同一份默认列表。"}
                ],
                "limits": "默认宽松模式会隐式把 `'42'` 转成 `42` 或把 `'true'` 转成 `True`；对金融金额或强类型接口建议显式开启严格模式。"
            },
            "computed-field-serializer": {
                "title": "自动计算总价、统一转驼峰命名并定制金额小数格式",
                "goal": "后端 Python 习惯用下划线命名（如 `unit_price`），但前端 JSON 常要驼峰命名（`unitPrice`），而且经常需要附带一个“由其他字段算出来的总价”字段。本案例演示如何用派生字段和自定义序列化器一次搞定输出格式。",
                "result_summary": "`model_dump` 自动带上计算出的 `total` 总价；导出 JSON 时字段名自动转为驼峰风格，且金额精准保留两位小数。",
                "explain": [
                    {"target": "@computed_field + @property", "text": "给模型加一个“现算现出”的派生字段（如单价×数量=总价），导出字典、JSON 和 Schema 时都会自动带上它。"},
                    {"target": "alias_generator=to_camel", "text": "一键把所有 Python 下划线字段名映射成前端常用的驼峰别名（`unit_price` → `unitPrice`），不用逐个手写别名。"},
                    {"target": "@field_serializer(when_used='json')", "text": "只在导出 JSON 时生效的格式定制器，比如把 `Decimal` 金额统一格式化成保留两位小数的字符串，避免浮点精度丢失。"}
                ],
                "modify": [
                    {"change": "调整金额或日期的导出格式", "how": "修改 `ser_decimal` 函数的返回值（例如加上货币符号或改成千分位格式）。"},
                    {"change": "换成大驼峰（PascalCase）别名", "how": "把 `alias_generator=to_camel` 换成 `to_pascal`，同时保留 `populate_by_name=True` 兼容原字段名构造。"}
                ],
                "limits": "`computed_field` 每次导出都会重新执行计算；如果计算很耗时，建议改用 `@cached_property` 缓存结果。"
            },
            "config-dict-strict-forbid": {
                "title": "给数据模型上“安全锁”：禁止多余字段、禁止隐式转型并锁定只读",
                "goal": "默认情况下，如果调用方拼错了字段名（把 `age` 写成 `agge`），Pydantic 会悄悄忽略它，埋下难查的 bug。本案例用 `ConfigDict` 一键收紧五道防线：拒收多余字段、关闭自动类型转换、赋值时重检、对象只读不可改、自动去掉文字首尾空格。",
                "result_summary": "拼写错误的多余字段、字符串冒充数字、非法修改属性和改动只读对象都会被立刻拦截，字符串两端空白被自动清理。",
                "explain": [
                    {"target": "extra='forbid'", "text": "默认会默默丢掉未声明的字段；改成 `'forbid'` 后，只要多传一个未知字段就立刻报错，专门抓拼写笔误。"},
                    {"target": "strict=True", "text": "关闭宽松转型，禁止 `'30'` 混充整数 `30`，确保进来的数据类型 100% 严丝合缝。"},
                    {"target": "frozen=True 与 validate_assignment", "text": "`frozen=True` 把对象锁成只读（防误改且可当字典键）；非冻结模型开启 `validate_assignment=True` 则在后续改属性时也会重新校验。"}
                ],
                "modify": [
                    {"change": "只对个别关键字段开启严格模式", "how": "去掉全局 `strict=True`，只在目标字段上写 `Field(strict=True)` 或使用 `StrictInt`。"},
                    {"change": "放行并保留未知扩展字段", "how": "把 `extra='forbid'` 改成 `extra='allow'`，适合兼容第三方不断新增字段的回调数据。"}
                ],
                "limits": "`strict=True` 在解析 JSON 文本时对日期字符串等类型的处理与解析 Python 字典略有差异，两种输入方式建议分别写测试。"
            },
            "discriminated-union-events": {
                "title": "同一份列表里混着点击、按键、滚动三种事件，按类型标签自动分流",
                "goal": "埋点日志或消息队列里，一个数组经常混着多种结构不同的事件（点击有坐标、按键有键名、滚动有距离）。本案例用“带判别标签的联合类型（Discriminated Union）”，让 Pydantic 看一眼 `type` 字段就直接选对模型，解析更快、报错也更精准。",
                "result_summary": "列表里的每个元素都被准确解析为对应的子模型；缺字段或遇到未知 `type` 时，报错只精准指向命中的那一个分支。",
                "explain": [
                    {"target": "Literal['click'] 固定标签", "text": "每个子模型用 `Literal` 声明自己专属的 `type` 取值，相当于给每种事件贴上唯一的身份徽章。"},
                    {"target": "Field(discriminator='type')", "text": "告诉 Pydantic“先看 `type` 字段再选模型”，避免挨个试错，既提速又不会吐出一大屏无关分支的报错。"},
                    {"target": "TypeAdapter(list[Event])", "text": "用来直接校验一个“事件列表”，不用专门为外层列表再套一层多余的 `BaseModel`。"}
                ],
                "modify": [
                    {"change": "新增一种事件（如页面曝光）", "how": "新建带 `type: Literal['expose']` 的子模型，把它并入 `Event = Annotated[Click | Key | Scroll | Expose, ...]` 即可。"},
                    {"change": "当标签藏在嵌套字段里时", "how": "把字符串判别器换成 `Discriminator(callable_fn)`，通过自定义函数提取嵌套标签。"}
                ],
                "limits": "所有参与分流的分支都必须包含同名的 `Literal` 标签字段；遇到清单之外的未知 `type` 会报 `union_tag_invalid`。"
            },
            "field-constraints-ge-le-pattern": {
                "title": "用 Field 限制数值上下限、字符长度与正则格式，一次找出全部错误",
                "goal": "只检查“是不是数字/字符串”往往不够，业务里还要限定“年龄 0–150”“百分比 0–100”“编号必须符合固定编码规则”。本案例用 `Field` 声明边界和正则，并在校验失败时一次性列出全部 6 处违规。",
                "result_summary": "合法数据顺利通过；非法输入一次性返回全部 6 个结构化错误（包含错误类型和具体提示），无需改一个错再跑一次。",
                "explain": [
                    {"target": "Field(ge=, le=, gt=)", "text": "直接声明数值边界：`ge` 表示大于等于、`le` 表示小于等于、`gt` 表示严格大于，免去满屏手写 `if` 判断。"},
                    {"target": "Field(pattern=...)", "text": "用正则表达式约束字符串格式（如工号、编码），底层由高性能 Rust 正则引擎执行。"},
                    {"target": "Annotated[float, Field(...)] 复用别名", "text": "把“0 到 100 的百分比”打包成一个可复用的类型别名 `Percent`，多个模型直接引用就能保持规则一致。"}
                ],
                "modify": [
                    {"change": "增加文本长度或倍数约束", "how": "在 `Field(...)` 里追加 `min_length=2, max_length=50` 或 `multiple_of=5`。"},
                    {"change": "把常用业务类型抽到公共模块", "how": "把 `Percent`、`PhoneNumber` 等 `Annotated` 别名放进 `types.py`，全项目统一导入使用。"}
                ],
                "limits": "`pattern` 使用 Rust 正则引擎，不支持前瞻/后顾（lookaround）等高级语法；遇到复杂正则需求请改用 `@field_validator`。"
            },
            "field-validator-normalize": {
                "title": "自动清洗脏输入：把邮箱去空格转小写、把逗号字符串拆成标签列表",
                "goal": "用户填的表单常常带着多余空格、大小写乱混，或者把多个标签用逗号挤在一个字符串里。本案例用 `@field_validator` 在类型检查前先自动整理原始输入，再在检查后执行业务规则校验。",
                "result_summary": "`'  Alice@Example.COM '` 被自动清洗成小写邮箱，逗号分隔的标签字符串被拆成干净列表，违规值会给出带字段名的明确报错。",
                "explain": [
                    {"target": "@field_validator(..., mode='before')", "text": "在 Pydantic 做类型检查之前先截住原始值，最适合做“把逗号字符串拆成列表”这类格式预处理。"},
                    {"target": "默认 mode='after'", "text": "在类型已经转换完毕后再运行，适合写“不能包含禁用词”这类纯业务规则，代码不用再担心类型不对。"},
                    {"target": "raise ValueError('...')", "text": "校验器里只要抛出 `ValueError`，Pydantic 会自动把它包装成统一的 `ValidationError` 并附带精确字段位置。"}
                ],
                "modify": [
                    {"change": "同时清洗多个文本字段", "how": "在装饰器里传入多个字段名，如 `@field_validator('email', 'username', mode='before')`。"},
                    {"change": "优先使用内置简单约束", "how": "如果只是测长度或大小范围，直接用 `Field(min_length=...)` 比写校验器更简洁，还能自动进 JSON Schema。"}
                ],
                "limits": "校验器里只应做纯内存清洗与判断，不要在里面查数据库或发网络请求；严格邮箱格式校验推荐安装 `email-validator` 后使用 `EmailStr`。"
            },
            "generic-api-response": {
                "title": "写一套通用分页外壳 `ApiResponse[Page[T]]`，一套代码校验所有接口返回",
                "goal": "项目里几十个接口的返回结构往往大同小异——外面都是 `{code, message, data: {total, items: [...]}}`，只有 `items` 里装的东西不同（用户、商品、订单）。本案例用泛型模型写一次外壳，就能复用校验任意业务列表。",
                "result_summary": "同一套泛型外壳分别成功校验了用户分页与商品分页，内层出错时路径能精确指出 `data.items.0.id`。",
                "explain": [
                    {"target": "BaseModel, Generic[T]", "text": "声明一个带“类型占位符 `T`”的模型外壳，把公共的分页和状态码字段只写一遍。"},
                    {"target": "ApiResponse[Page[User]]", "text": "使用时把 `User` 或 `Product` 填进方括号，Pydantic 会自动生成对应的具体强类型校验器。"},
                    {"target": "T | None 可选负载", "text": "当接口失败时 `data` 可能为空，标注为 `T | None` 就能同时兼容成功带数据和失败无数据两种响应。"}
                ],
                "modify": [
                    {"change": "套用到自己的业务实体（如订单）", "how": "定义 `Order(BaseModel)` 后直接使用 `ApiResponse[Page[Order]].model_validate_json(...)` 即可。"},
                    {"change": "增加分页游标字段", "how": "在 `Page[T]` 中加上 `next_cursor: str | None = None`，全项目所有分页接口同步生效。"}
                ],
                "limits": "如果不填方括号里的具体类型（直接用裸 `Page`），`T` 会退化成 `Any`，内层列表元素将不会被校验。"
            },
            "json-schema-generation": {
                "title": "从 Python 模型一键导出标准 JSON Schema，直接喂给大模型或接口文档",
                "goal": "给大模型配置函数调用（Tool Calling）或给前端写表单校验时，手写几十行 JSON Schema 既枯燥又容易写错。本案例演示用 `model_json_schema()` 从 Pydantic 模型直接导出标准 Schema，所有范围、枚举和中文说明自动带入。",
                "result_summary": "导出完整的 JSON Schema 字典，并通过断言确认 `minimum`、`maximum`、`enum` 和 `required` 约束全部准确写入。",
                "explain": [
                    {"target": "model_json_schema()", "text": "把 Python 类定义翻译成跨语言通用的 JSON Schema 字典，可直接 `json.dumps()` 存盘或传给 OpenAI/Claude 工具定义。"},
                    {"target": "Field(description='...')", "text": "写在字段上的中文说明会自动写入 Schema 的 `description`，大模型就是靠这段文字理解每个参数该怎么填。"},
                    {"target": "json_schema_extra", "text": "在 `ConfigDict` 里追加示例值（`examples`）或自定义扩展字段，让导出的文档更易懂。"}
                ],
                "modify": [
                    {"change": "直接拿去给大模型做函数调用参数定义", "how": "把 `SearchParams.model_json_schema()` 赋给工具定义的 `parameters` 或 `input_schema` 即可。"},
                    {"change": "按“导出视图”而非“输入视图”生成 Schema", "how": "调用 `model_json_schema(mode='serialization')`，让 Schema 包含 `@computed_field` 等导出字段。"}
                ],
                "limits": "Pydantic 负责从 Python 模型正向导出 JSON Schema；如果要反过来根据已有 Schema 生成 Python 代码，需要配合 `datamodel-code-generator`。"
            },
            "model-dump-serialization": {
                "title": "灵活控制模型导出：自动隐藏密码、去掉空值或只导出修改过的字段",
                "goal": "同一个用户对象，存数据库要原样保存，返回给前端必须藏掉密码哈希、把时间转成字符串，做局部更新（PATCH）时又只想输出用户实际改过的字段。本案例演示 `model_dump` 与 `model_dump_json` 的全套导出开关。",
                "result_summary": "同一个实例按需导出了 Python 字典、JSON 兼容字典和 JSON 字符串，敏感字段 `password_hash` 在所有输出中均被自动隐藏。",
                "explain": [
                    {"target": "Field(exclude=True)", "text": "给密码、密钥等敏感字段贴上“永不导出”标签，不管谁调用 `model_dump()` 都不会意外泄露。"},
                    {"target": "mode='json'", "text": "自动把 `datetime`、UUID、Decimal 等 JSON 原生不支持的 Python 对象转成标准字符串，导出后的字典可直接交给 `json.dumps`。"},
                    {"target": "by_alias / exclude_none / exclude_unset", "text": "三个最常用的导出滤镜：分别用于输出别名、去掉值为 `None` 的字段，以及只保留调用方显式传过值的字段（PATCH 更新神器）。"}
                ],
                "modify": [
                    {"change": "一键导出给前端接口返回", "how": "使用 `user.model_dump(mode='json', by_alias=True, exclude_none=True)`，省去手动拼装响应字典。"},
                    {"change": "临时只导出公开的几个字段", "how": "传入白名单 `user.model_dump(include={'id', 'name'})`，其余字段全部过滤。"}
                ],
                "limits": "示例中顺带展示的 `model_construct` 会跳过校验，只适合在已经 100% 信任的内部数据上提速，绝不要直接喂给外部用户输入。"
            },
            "model-validator-cross-field": {
                "title": "检查跨字段业务规则：退房日期必须晚于入住日期、两次密码必须一致",
                "goal": "有些规则光看单个字段没法判断——比如“退房日期本身合法，但比入住日期还早”，或者“两次输入的密码必须一模一样”。本案例用 `@model_validator` 在整条记录层面做联动检查，并兼容旧版字段别名。",
                "result_summary": "结束早于开始的日期区间和不一致的密码被准确拦截；合法的预订记录则顺利通过并算出入住天数 `nights`。",
                "explain": [
                    {"target": "@model_validator(mode='after')", "text": "在所有单字段都校验通过后运行，拿到完整的 `self` 实例，可以自由比较任意两个字段之间的关系。"},
                    {"target": "@model_validator(mode='before')", "text": "在字段解析前拦截整个原始字典，适合把老接口传来的旧字段名统一改写映射成新字段名。"},
                    {"target": "@property 业务派生属性", "text": "数据校验通过后，直接在模型上挂 `nights` 等只读属性，把业务计算和数据结构收拢在一处。"}
                ],
                "modify": [
                    {"change": "增加更多联动条件（如最长只能订 30 晚）", "how": "在 `after` 校验器里加一句 `if (self.end - self.start).days > 30: raise ValueError('单次预订不能超过 30 晚')`。"},
                    {"change": "让算出来的 nights 也随 JSON 一起输出", "how": "把 `@property` 升级为 `@computed_field` + `@property`。"}
                ],
                "limits": "在 `mode='after'` 模型级校验器里抛出的错误，其 `loc` 位置为空（归属整个对象而非某个单字段），前端展示时需按业务约定映射到具体输入框。"
            },
            "nested-models-order": {
                "title": "一次性校验多层嵌套订单（含地址和商品明细），出错精准定位到第几行",
                "goal": "真实接口的 JSON 往往是树状多层嵌套的：一张订单里嵌套着收货地址对象，还挂着一个商品明细数组。本案例用子模型组合出完整订单树，一次校验全部层级，并演示出错时如何精准定位到 `items.0.qty`。",
                "result_summary": "合法订单被解析为可直接调用 `order.total()` 的强类型对象；商品数量出错时，错误路径精准指明 `('items', 0, 'qty')`。",
                "explain": [
                    {"target": "address: Address 与 items: list[Item]", "text": "只要把另一个 `BaseModel` 当作字段类型，Pydantic 就会自动递归往下校验每一层子对象和列表元素。"},
                    {"target": "err['loc'] 精确定位路径", "text": "报错里的 `loc` 是由字段名和列表下标组成的路径元组，前端或日志一眼就能定位到是“第 1 件商品的数量错了”。"},
                    {"target": "Order.total() 业务方法", "text": "解析完成后拿到的是活生生的 Python 对象，可以直接在类上挂汇总金额等方法，彻底告别层层 `order['items'][0]['price']`。"}
                ],
                "modify": [
                    {"change": "允许收货地址可选（如虚拟商品免邮）", "how": "把 `address: Address` 改成 `address: Address | None = None`。"},
                    {"change": "限制订单至少包含一件商品", "how": "改成 `items: list[Item] = Field(min_length=1)`，空购物车会被自动拦住。"}
                ],
                "limits": "超深层或几万条元素的巨型嵌套 JSON 校验耗时与节点数成正比；如果存在树形自引用（如评论回复评论），需使用前向引用并调用 `model_rebuild()`。"
            },
            "settings-from-env": {
                "title": "用 pydantic-settings 读取环境变量，自动转成带类型检查的配置对象",
                "goal": "用标准库 `os.getenv('PORT')` 读配置时，拿到的永远是字符串，还得自己转整数、转布尔值、检查端口合不合法。本案例用 `pydantic-settings` 声明 `AppSettings`，自动读取带前缀的环境变量并完成类型转换与范围校验。",
                "result_summary": "字符串环境变量被自动转换成 `bool`、`int`、`list` 等正确类型；端口超出 1–65535 范围时立刻报 `less_than_equal` 错误。",
                "explain": [
                    {"target": "BaseSettings（独立包 pydantic-settings）", "text": "专门用于应用配置的基类，会自动去系统环境变量和 `.env` 文件里找同名配置项。"},
                    {"target": "env_prefix='MYAPP_'", "text": "只读取以 `MYAPP_` 开头的环境变量（如 `MYAPP_PORT`），避免和系统里其他程序的环境变量撞名。"},
                    {"target": "配置覆盖优先级", "text": "遵循“代码显式传参 > 系统环境变量 > `.env` 文件 > 模型默认值”，本地开发和线上部署切换极其丝滑。"}
                ],
                "modify": [
                    {"change": "从项目根目录的 .env 文件加载配置", "how": "在 `model_config` 里保留 `env_file='.env'`，把本地测试配置放进 `.env` 且加进 `.gitignore`。"},
                    {"change": "保护数据库密码或 API Key 不被日志误打印", "how": "把敏感配置的类型写成 `SecretStr`，打印配置对象时会自动打码成 `**********`。"}
                ],
                "limits": "需要单独安装 `pydantic-settings` 包；列表型环境变量需按 JSON 数组格式（如 `'[\"a\",\"b\"]'`）写入。"
            },
            "type-adapter-no-model": {
                "title": "不想专门建类？用 TypeAdapter 直接校验列表、字典或 dataclass",
                "goal": "有时候你只想校验一个 JSON 数组（比如 `[1, 2, '3']`），或者校验已有代码里的 `dataclass`/`TypedDict`，专门为它套一层 `BaseModel` 显得很啰嗦。本案例用 `TypeAdapter` 直接给任意 Python 类型加上校验和序列化能力。",
                "result_summary": "`list[int]`、`dict[str, float]`、`TypedDict` 和普通 `dataclass` 全部成功完成类型校验、自动转换与导出。",
                "explain": [
                    {"target": "TypeAdapter(T)", "text": "为任意类型标注（列表、字典、联合类型、dataclass 等）单独构建一套 Pydantic 校验器，无需继承 `BaseModel`。"},
                    {"target": "validate_python / validate_json", "text": "分别校验内存里的 Python 对象和原始 JSON 文本，接口风格与 `BaseModel` 保持一致。"},
                    {"target": "dump_json / json_schema", "text": "校验完同样支持高速导出 JSON 字节串和生成 JSON Schema，能力一点不缩水。"}
                ],
                "modify": [
                    {"change": "直接解析接口返回的对象数组", "how": "在模块顶层创建 `UsersAdapter = TypeAdapter(list[User])`，每次收到列表 JSON 直接调 `UsersAdapter.validate_json(raw)`。"},
                    {"change": "校验带约束的字典映射", "how": "传入 `TypeAdapter(dict[str, Annotated[float, Field(ge=0)]])`，确保字典里所有值都是非负数。"}
                ],
                "limits": "创建 `TypeAdapter` 对象本身有初始化开销，应该在模块级创建一次后反复复用，不要写在循环或接口函数内部每次重建。"
            },
            "validation-error-handling": {
                "title": "把 Pydantic 报错整理成干净的中文提示列表，直接返回给前端",
                "goal": "Pydantic 默认抛出的 `ValidationError` 原文偏英文且信息较长，直接丢给普通用户看体验不好。本案例演示如何遍历 `exc.errors()`，把底层错误码映射成统一的 `{field, code, message}` 中文错误列表。",
                "result_summary": "输出可直接作为 HTTP 400 响应体的结构化错误列表；连损坏的非法 JSON 文本也能被统一收口成同一套格式。",
                "explain": [
                    {"target": "exc.errors()", "text": "返回由字典组成的错误明细列表，每条都精确标明了错误类型 `type`、字段路径 `loc`、说明 `msg` 和触发错误的原始值 `input`。"},
                    {"target": "按 error type 映射中文提示", "text": "`type`（如 `missing`、`greater_than_equal`）是稳定不变的机器错误码，拿它做中文或多语言翻译最可靠。"},
                    {"target": "统一收口非法 JSON", "text": "用 `model_validate_json` 时，哪怕对方传的压根不是合法 JSON，也会统一抛出 `ValidationError`（`type='json_invalid'`），不用写两套异常处理。"}
                ],
                "modify": [
                    {"change": "接入 FastAPI 或 Flask 全局异常处理", "how": "在框架的异常处理器里调用 `to_api_errors(exc)`，让全站所有参数错误返回统一格式。"},
                    {"change": "对外隐藏 input 防止敏感数据回显", "how": "组装返回字典时删掉 `input` 字段，避免用户输错密码或身份证号时被原样反射回响应体。"}
                ],
                "limits": "默认 `errors()` 中的 `input` 字段包含用户提交的原始值，写入日志或返回前端前需评估是否涉及隐私脱敏。"
            }
        }
    },
    "api-serving/httpx": {
        "taxonomy": [
            {
                "id": "sync",
                "name": "最常用的同步网页请求（GET / POST）",
                "description": "像 requests 一样简单直白地发起 GET 读取和 POST 提交 JSON，并拿到响应结果。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["get", "读取数据（GET）"], ["post", "提交 JSON（POST）"]]
            },
            {
                "id": "async",
                "name": "高并发异步请求客户端",
                "description": "在 `async` 异步程序里复用连接池高效发请求，适合同时抓多个接口。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [["client", "异步客户端（AsyncClient）"]]
            },
            {
                "id": "resilience",
                "name": "超时保护与失败自动重试",
                "description": "防止慢接口无限卡死程序，并在服务端临时 503 繁忙时自动退避重试。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["timeout", "超时控制（Timeout）"], ["retry", "失败自动重试"]]
            },
            {
                "id": "transfer",
                "name": "大文件流式下载与表单上传",
                "description": "边下载边读避免撑爆内存，或把本地文件按表单格式上传给后端。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["stream", "分块流式读取"], ["multipart", "文件表单上传"]]
            },
            {
                "id": "auth-test",
                "name": "统一携带认证令牌与离线模拟测试",
                "description": "给所有请求自动加上身份认证头，或不连真网直接用 Mock 测通客户端逻辑。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["auth", "统一认证请求头"], ["mock", "离线模拟测试（MockTransport）"]]
            }
        ],
        "cases": {
            "async-client-get": {
                "title": "用异步客户端（AsyncClient）复用连接池，高效发起异步 GET 请求",
                "goal": "在 FastAPI、爬虫或需要同时调用几十个接口的异步程序里，同步发请求会把整个程序卡住。本案例用 `async with httpx.AsyncClient()` 创建异步客户端，在同一连接池上连续发起异步请求并自动回收连接。",
                "result_summary": "两次异步请求 `/ping` 均成功返回 `pong=True`，且退出代码块时连接池自动关闭。",
                "explain": [
                    {"target": "async with httpx.AsyncClient()", "text": "创建一个支持 `await` 的异步 HTTP 客户端并复用底层 TCP 连接；离开 `async with` 块会自动安全关闭所有连接。"},
                    {"target": "await client.get(...)", "text": "等待网络响应期间把控制权交还给事件循环，让程序能同时干别的事，不会原地死等。"},
                    {"target": "连接池复用优势", "text": "对同一个网站连续发多条请求时，复用同一个 `AsyncClient` 能省去反复握手建连的开销，速度明显更快。"}
                ],
                "modify": [
                    {"change": "同时并发请求 10 个接口大幅提速", "how": "用 `await asyncio.gather(*(client.get(u) for u in urls))` 一次性并发发出所有请求。"},
                    {"change": "限制最大并发连接数防被对方封禁", "how": "初始化时传入 `limits=httpx.Limits(max_connections=20)` 控制并发上限。"}
                ],
                "limits": "不要在已经运行事件循环的环境（如 FastAPI 路由函数或 Jupyter Notebook）里再次调用 `asyncio.run()`，直接 `await` 即可。"
            },
            "auth-headers": {
                "title": "在客户端统一配置身份认证令牌与追踪头，省去每次手动传参",
                "goal": "对接第三方 API 时，几乎每个请求都要带 `Authorization: Bearer ...` 令牌和自定义的请求追踪编号（`X-Request-Id`）。本案例在初始化 `Client` 时把公共请求头一次配好，后续发请求自动带上，且允许单次请求按需覆盖。",
                "result_summary": "服务端成功收到统一注入的 `Bearer` 认证头和自定义 `X-Request-Id` 请求头。",
                "explain": [
                    {"target": "Client(headers={...})", "text": "在客户端级别设定默认请求头，之后用这个客户端发出的每一条 GET/POST 都会自动携带，避免漏传。"},
                    {"target": "Authorization: Bearer <token>", "text": "现代 Web API 最通用的身份通行证格式，把令牌放进请求头比放进网址更安全（不会留在浏览器历史里）。"},
                    {"target": "单次请求按需覆盖", "text": "如果某一条特殊请求需要换一个 `X-Request-Id`，在 `client.get(..., headers={...})` 里单独传入即可覆盖默认值。"}
                ],
                "modify": [
                    {"change": "对接账号密码基础认证（Basic Auth）", "how": "无需手动拼 Base64，直接传 `auth=('username', 'password')` 即可。"},
                    {"change": "自动刷新过期的 OAuth 令牌", "how": "继承 `httpx.Auth` 编写自定义认证类，在遇到 401 时自动续期并重发请求。"}
                ],
                "limits": "千万不要把真实的 API Key 或 Bearer Token 写死在代码仓库里，务必通过 `os.environ` 从环境变量读取。"
            },
            "mock-transport-testing": {
                "title": "不用连真网！用 MockTransport 在本地模拟接口正常返回与 404 报错",
                "goal": "测试调用第三方 API 的代码时，连真网又慢又可能花钱，还很难稳定复现 404 或 500 报错。本案例用 `httpx.MockTransport` 接管底层网络层，按访问路径返回预设的 JSON 响应，秒速测通正常读取、新建与 404 三条分支。",
                "result_summary": "获取、创建和访问不存在路径（404）三种分支均按预期返回并全部通过断言，全程零真实网络请求。",
                "explain": [
                    {"target": "httpx.MockTransport(handler)", "text": "把 HTTP 客户端的“网线”插到你写的一个本地 Python 函数上：每次发请求都会转交这个函数，由它直接返回假的 `httpx.Response`。"},
                    {"target": "按 URL 路径分流模拟", "text": "在 `handler(request)` 里检查 `request.url.path` 和 `request.method`，就能在同一套客户端里同时模拟成功和各种异常状态码。"},
                    {"target": "零改动测业务代码", "text": "上层业务代码照常调用 `client.get()`/`client.post()`，完全感知不到底层换成了模拟通道，测试真实度极高。"}
                ],
                "modify": [
                    {"change": "校验客户端发出去的请求体对不对", "how": "在 `handler` 里用 `json.loads(request.content)` 检查业务代码拼出来的参数是否正确。"},
                    {"change": "模拟网络断连或超时异常", "how": "在 `handler` 里直接 `raise httpx.ConnectTimeout('simulated')`，验证上层异常捕获是否生效。"}
                ],
                "limits": "MockTransport 只覆盖应用层 HTTP 逻辑，不会真正经过 DNS 解析、TLS 证书校或系统代理，上线前仍需做真实联调。"
            },
            "multipart-upload": {
                "title": "像网页点“上传附件”一样，用 multipart 表单把文件传给服务器",
                "goal": "上传文档、图片或 CSV 给后端接口时，不能把二进制塞进普通 JSON，而要用标准的 `multipart/form-data` 表单格式。本案例用 `AsyncClient` 的 `files=` 参数上传一段文本文件，并验证服务端准确收到文件字节数与预览内容。",
                "result_summary": "文件上传返回成功，服务端准确回显 20 字节大小和文件内容预览。",
                "explain": [
                    {"target": "files={'file': (文件名, 字节内容, 文件类型)}", "text": "传给 `files=` 的三元组会自动让 httpx 组装规范的 `multipart/form-data` 边界和请求头，省去手拼协议的痛苦。"},
                    {"target": "支持直接传内存字节或本地文件句柄", "text": "既可以传 `b'...'` 内存字节（测试很方便），也可以直接传 `open('report.pdf', 'rb')` 上传硬盘上的真实文件。"},
                    {"target": "ASGITransport 本地直连验证", "text": "无需真的监听端口，直接把 httpx 连到内存里的 FastAPI 应用上，跑完上传全链路验证。"}
                ],
                "modify": [
                    {"change": "一次同时上传多个文件", "how": "在 `files` 字典里再加一组键值对，或传入列表 `[('files', (...)), ('files', (...))]`。"},
                    {"change": "上传文件的同时附带普通表单字段（如备注）", "how": "在同一次 `post` 调用里同时传入 `data={'note': '3月报表'}` 和 `files={...}`。"}
                ],
                "limits": "FastAPI/Starlette 服务端解析表单上传需要安装 `python-multipart`；且 `httpx 0.28+` 的 `ASGITransport` 只能配合 `AsyncClient` 使用。"
            },
            "retries-transport-pattern": {
                "title": "对方服务临时报 503 繁忙时，自动拉长间隔重试直到成功",
                "goal": "网络抖动或上游服务重启时，经常会短暂返回 503（服务暂不可用），隔一两秒再试就能恢复。由于 httpx 默认只重试连接失败、不自动重试 503，本案例演示如何在应用层写一个带退避等待的重试包装函数。",
                "result_summary": "前两次请求收到 503 后自动等待重试，第 3 次成功拿到 200 状态码。",
                "explain": [
                    {"target": "应用层有限次重试循环", "text": "明确限定最大重试次数，只对 502/503/504/429 等临时故障重试，避免遇到 404 或 401 时无意义死循环。"},
                    {"target": "退避等待（Backoff）", "text": "每次失败后稍微多等一会儿再试，既给上游服务恢复时间，也防止把刚恢复的服务器瞬间打挂。"},
                    {"target": "用 MockTransport 稳定复现 503", "text": "通过计数器让前两次固定吐 503、第三次吐 200，保证这段容错代码在本地随时可测。"}
                ],
                "modify": [
                    {"change": "限制只对安全的只读请求重试", "how": "只在 `GET`/`HEAD` 等幂等请求上启用自动重试，防止重复提交订单或重复扣款。"},
                    {"change": "接入更专业的 tenacity 重试库", "how": "需要指数退避 + 随机抖动 + 日志回调时，可用 `@retry` 装饰器替代手写循环。"}
                ],
                "limits": "对非幂等 `POST`（如创建订单、扣费）盲目重试可能造成重复操作，必须配合服务端幂等键（Idempotency-Key）才能安全重试。"
            },
            "streaming-response": {
                "title": "下载大文件或长响应时边下边读，不一次性塞爆内存（流式响应）",
                "goal": "如果一次性把几百 MB 的文件或长视频读进 `resp.content`，程序内存会瞬间暴涨甚至崩溃。本案例用 `client.stream()` 配合 `aiter_bytes()`，把响应拆成小块边接收边处理，内存占用始终保持极低。",
                "result_summary": "按顺序分 3 个数据块流式接收全部响应字节并完整拼接。",
                "explain": [
                    {"target": "async with client.stream('GET', ...)", "text": "只先读取响应头，不急着把整个正文拉进内存，等你主动迭代时才一点点从网络读取。"},
                    {"target": "async for chunk in resp.aiter_bytes()", "text": "每次只取一小块原始字节（chunk），读完立刻处理或写盘，内存里永远只留当前这一小块。"},
                    {"target": "实时进度与早停能力", "text": "流式读取还能顺便累加已下载字节数画进度条，或者发现文件头不对时中途直接断开省流量。"}
                ],
                "modify": [
                    {"change": "边下载边直接写入本地磁盘文件", "how": "在 `with open('out.bin', 'wb') as f:` 里循环执行 `f.write(chunk)`，下载 10 GB 文件也只占几 MB 内存。"},
                    {"change": "按行流式读取文本日志或 SSE 事件", "how": "把 `aiter_bytes()` 换成 `aiter_lines()`，每来一行文本立刻解析。"}
                ],
                "limits": "在 `httpx 0.28+` 中，本地测试用的 `ASGITransport` 仅支持异步 `AsyncClient`，若要测试同步 `Client.stream` 需连真实或本地 `HTTPServer`。"
            },
            "sync-get-json": {
                "title": "最简同步 GET 请求：访问接口并直接把返回的 JSON 转成 Python 字典",
                "goal": "写日常脚本、调公开 API 或查内部服务数据时，同步 GET 是使用频率最高的操作。本案例启动一个轻量本机临时服务，用 `httpx.Client` 发出 GET 请求、检查状态码并一键解析 JSON。",
                "result_summary": "拿到状态码 200，并成功从返回的 JSON 中读取 `hello` 字段。",
                "explain": [
                    {"target": "with httpx.Client() as client", "text": "httpx 的同步客户端，写法和大家熟悉的 `requests` 几乎一致，但原生支持 HTTP/2 且资源管理更规范。"},
                    {"target": "resp.raise_for_status() 与 resp.json()", "text": "前者在状态码不是 2xx 时立刻抛异常（防静默吞错），后者直接把响应体解析成 Python 字典或列表。"},
                    {"target": "内置短生命周期 HTTPServer", "text": "本案例在本地起一个用完即关的微型服务，让你不依赖外网也能跑通完整的真实同步 HTTP 往返。"}
                ],
                "modify": [
                    {"change": "改成请求真实的线上接口", "how": "删掉本机临时服务代码，给 `httpx.Client(base_url=...)` 填上目标网站域名即可。"},
                    {"change": "附带网址查询参数（如 ?page=1&limit=10）", "how": "传入 `client.get('/items', params={'page': 1, 'limit': 10})`，httpx 会自动帮你做 URL 编码。"}
                ],
                "limits": "同步客户端会阻塞当前线程直到响应返回；如果要同时抓几百个网址，建议切到 `AsyncClient`。"
            },
            "sync-post-json": {
                "title": "同步 POST 提交 JSON 数据：把 Python 字典发给后端并读取回显",
                "goal": "向后端创建记录、提交表单或调用 Webhook 通知时，最常见的是发一个带 JSON 正文的 POST 请求。本案例演示用 `client.post(..., json=...)` 自动完成编码和请求头设置，并读取服务端回显确认。",
                "result_summary": "成功提交商品数据，服务端正确回显 `name` 和 `qty` 字段。",
                "explain": [
                    {"target": "json={...} 参数", "text": "传给 `json=` 的 Python 字典会自动被转成 UTF-8 编码的 JSON 字节，并自动添上 `Content-Type: application/json` 请求头。"},
                    {"target": "resp.json() 验收回显", "text": "服务端处理完通常会返回新建记录的 ID 或回显数据，直接调用 `.json()` 即可取出做后续逻辑。"},
                    {"target": "本地真实 HTTP 闭环", "text": "通过标准库微型服务验证真实的 POST 请求体收发，零外网依赖即可反复演练。"}
                ],
                "modify": [
                    {"change": "自己控制 JSON 序列化（如保留中文不转义）", "how": "改用 `content=json.dumps(payload, ensure_ascii=False).encode('utf-8')` 并手动传 `headers={'Content-Type': 'application/json'}`。"},
                    {"change": "提交传统表单（application/x-www-form-urlencoded）", "how": "把 `json=` 换成 `data={'user': 'alice', 'role': 'admin'}` 即可。"}
                ],
                "limits": "本案例在本地回环地址演示，不涉及 HTTPS 证书验证；生产环境请确保目标接口使用 HTTPS 并保持默认证书校验开启。"
            },
            "timeout-config": {
                "title": "给网络请求设好超时红线，遇到慢接口果断中止并优雅捕获异常",
                "goal": "外部接口偶尔会卡死几十秒甚至永不响应；如果不设超时，你的整个程序或后台任务就会被拖死。本案例演示如何用 `httpx.Timeout` 精细控制连接、读取和写入超时，并安全捕获 `ReadTimeout` 异常。",
                "result_summary": "快速接口正常返回结果；超过读取时限的慢接口精准触发 `httpx.ReadTimeout` 并被安全捕获。",
                "explain": [
                    {"target": "httpx.Timeout(connect=, read=, write=, pool=)", "text": "把一次请求拆成 4 个阶段分别限时：连不上服务器（connect）可以很快放弃，但等大模型回复（read）可以给长一点。"},
                    {"target": "except httpx.ReadTimeout", "text": "专门捕获“服务器接了请求但迟迟不吐数据”的超时错误，方便记录告警、重试或给用户返回友好降级提示。"},
                    {"target": "httpx 默认自带 5 秒超时", "text": "相比 `requests` 默认永不超时，httpx 默认 5 秒更安全，但调用慢接口（如大模型推理）时通常需要主动调大 `read` 超时。"}
                ],
                "modify": [
                    {"change": "四个阶段统一设成同一个超时秒数", "how": "简写为 `httpx.Timeout(10.0)`，连接、读取、写入和等待连接池都统一限 10 秒。"},
                    {"change": "给单次慢请求临时放宽超时", "how": "在具体的 `client.get('/slow', timeout=30.0)` 里单独覆盖客户端默认超时。"}
                ],
                "limits": "在本地 `ASGITransport` 下超时行为接近真实网络，但无法模拟 TCP 建连缓慢或 DNS 卡顿，上线前需针对真实外网调优。"
            }
        }
    },
    "eval-observability/pytest": {
        "taxonomy": [
            {
                "id": "first-tests",
                "name": "写出并跑通第一个自动化测试",
                "description": "用最简单的 assert 写验证函数，让 pytest 自动发现并报告通过或失败。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["basic", "入门断言与运行"]]
            },
            {
                "id": "fixtures",
                "name": "复用测试准备与自动清理（Fixture）",
                "description": "把重复的造假数据、建客户端、关连接抽成可复用夹具，让每个测试干净省心。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["share", "共享准备数据"], ["teardown", "测完自动清理"], ["factory", "按需造多个实例"]]
            },
            {
                "id": "parametrize-marks",
                "name": "一套代码测多组输入与分组筛选",
                "description": "用参数化避免复制粘贴测试函数，并用标签灵活跳过或只跑指定用例。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["parametrize", "多组输入批量测"], ["marks", "跳过与按标签筛选"]]
            },
            {
                "id": "isolation",
                "name": "安全隔离临时文件、环境变量与外部依赖",
                "description": "用自动清理的临时目录写文件，用替身替换环境变量和联网客户端，离线秒跑测试。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["tmp", "自动清理的临时目录"], ["patch", "临时替换环境与依赖"]]
            },
            {
                "id": "observe",
                "name": "容忍小数误差与检查程序日志",
                "description": "安全比较浮点数相似度（避免 0.1+0.2!=0.3 踩坑），并验证关键日志是否按预期打印。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [["approx", "小数近似比对"], ["caplog", "检查日志输出"]]
            },
            {
                "id": "async-llm",
                "name": "测试异步函数与异步 AI 客户端",
                "description": "用 pytest-asyncio 直接测试 `async def` 异步代码，贴近现代 Agent 和后端写法。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["asyncio", "异步测试（pytest-asyncio）"]]
            },
            {
                "id": "common",
                "name": "让测试报告更好读",
                "description": "给每组参数化测试起清晰的中文或业务别名，失败时一眼定位。",
                "color": "slate",
                "kind": "common",
                "groups": [["ids", "给用例起可读别名"]]
            }
        ],
        "cases": {
            "approx-embedding-score": {
                "title": "安全比对小数分数：用 pytest.approx 容忍浮点微误差",
                "goal": "在计算机里算向量余弦相似度或金额折扣时，常会出现 `0.9999999999999999` 而不是精确的 `1.0`，直接写 `==` 会莫名其妙报错。本案例用 `pytest.approx` 在合理误差范围内比对浮点分数，让数值测试既严谨又不脆弱。",
                "result_summary": "1 项测试通过：在设定的绝对/相对容差范围内，近似 1.0 的相似度分数顺利通过断言。",
                "explain": [
                    {"target": "pytest.approx(1.0, abs=1e-5)", "text": "告诉 pytest“只要实际值和 1.0 的差距不超过 0.00001 就算相等”，彻底告别二进制浮点精度坑。"},
                    {"target": "abs= 与 rel= 两种容差", "text": "`abs` 是绝对误差上限（适合接近 0 的数），`rel` 是相对比例误差（默认百万分之一），可按场景自由指定。"},
                    {"target": "不止能比单个小数", "text": "`pytest.approx` 同样可以直接套在数字列表、NumPy 数组甚至字典的值上，一行比完一整组向量。"}
                ],
                "modify": [
                    {"change": "收紧误差故意看一次失败报告", "how": "把 `abs=1e-5` 改成 `abs=1e-15`，观察 pytest 如何清晰打印出实际值与允许区间。"},
                    {"change": "直接比对整条向量或指标字典", "how": "写成 `assert scores == pytest.approx({'precision': 0.92, 'recall': 0.88}, abs=1e-3)`。"}
                ],
                "limits": "`approx` 只解决浮点计算本身的微小舍入误差；至于业务上“相似度 ≥ 0.8 才算合格”，应直接用 `assert score >= 0.8`。"
            },
            "asyncio-mock-llm": {
                "title": "用 pytest-asyncio 测试异步函数：离线验证 async AI 客户端",
                "goal": "现代 AI 应用和 FastAPI 后端大量使用 `async/await` 异步函数，但标准 pytest 默认不会自动 `await` 异步测试。本案例配置 `pytest-asyncio` 并在全离线假客户端上跑通单次和批量异步调用测试。",
                "result_summary": "2 项异步测试全部通过，单次与并发批量调用 `acomplete` 均返回预期结果。",
                "explain": [
                    {"target": "asyncio_mode = auto", "text": "开启自动模式后，pytest-asyncio 会自动识别所有 `async def test_*` 函数并替你放进事件循环运行，免去每个函数都写装饰器。"},
                    {"target": "AsyncFakeLLM 本地替身", "text": "用内存里的异步假客户端模拟大模型 `acomplete`，既能验证 `await` 和并发逻辑，又不花一分钱 API 费、断网也能秒跑。"},
                    {"target": "显式标记与自动模式二选一", "text": "如果项目里只想让部分测试跑异步，也可以不设 auto，而在具体函数上挂 `@pytest.mark.asyncio`。"}
                ],
                "modify": [
                    {"change": "测试异步超时兜底逻辑", "how": "在 `acomplete` 里加 `await asyncio.sleep(0.2)`，并用 `asyncio.wait_for(..., timeout=0.05)` 断言触发 `TimeoutError`。"},
                    {"change": "测试并发限流或批量汇总", "how": "用 `asyncio.gather` 同时调用 5 次 `acomplete`，断言总耗时接近单次而非 5 倍。"}
                ],
                "limits": "本案例使用本地假客户端验证异步测试写法（验证状态为 mock），真实网络波动和 SDK 异常仍需在集成测试阶段补充。"
            },
            "basic-first-test": {
                "title": "写出并跑通第一个 pytest 测试：用普通 assert 自动验收代码",
                "goal": "很多新手以为写自动化测试要背一堆复杂的框架语法，其实 pytest 最迷人的地方就是只用 Python 自带的 `assert` 语句。本案例在临时目录生成一份标准测试文件，用一行命令自动发现并执行两个断言。",
                "result_summary": "2 项断言全部通过（`2 passed`），进程返回退出码 0 并打印中文摘要。",
                "explain": [
                    {"target": "test_*.py 与 def test_*", "text": "pytest 的自动发现约定：只要文件名以 `test_` 开头、函数名以 `test_` 开头，运行 pytest 就会自动找到并执行它们。"},
                    {"target": "python -m pytest -q", "text": "以精简模式运行测试；退出码 0 代表全员通过，非 0 代表有失败，可直接接入 GitHub Actions 做自动把关。"},
                    {"target": "原生 assert 报错自带现场还原", "text": "pytest 会自动把失败时左右两边的真实变量值展开给你看，不需要记 `assertEqual` 之类的方法名。"}
                ],
                "modify": [
                    {"change": "故意改坏一个断言看错误提示长什么样", "how": "把 `assert add(2, 3) == 5` 改成 `== 6`，观察 pytest 精准标出 `assert 5 == 6` 及非零退出码。"},
                    {"change": "显示每一条测试的完整名字", "how": "把 `-q` 换成 `-v`（verbose），终端会逐行打印每个测试函数的通过状态。"}
                ],
                "limits": "本案例聚焦最简入门流程；中大型项目通常会在 `pyproject.toml` 里统一配置 `testpaths`、`markers` 和默认参数。"
            },
            "caplog-capture-logger": {
                "title": "自动检查程序有没有打出关键日志：用 caplog 捕获并断言日志内容",
                "goal": "线上排障高度依赖日志（比如“请求长度超限打印了 WARNING 告警”），但代码改来改去很容易不小心把关键日志删了。本案例用 pytest 内置的 `caplog` 夹具在测试里截获标准 `logging` 输出，确保关键日志文本和级别按预期触发。",
                "result_summary": "1 项测试通过：成功捕获 `llm.app` 发出的日志，并确认包含「请求模型 prompt_len=11」和对应告警。",
                "explain": [
                    {"target": "caplog 内置夹具", "text": "无需自己配假文件或改日志处理器，只要在测试函数参数里写上 `caplog`，pytest 就会自动帮你录下运行期间的所有日志。"},
                    {"target": "with caplog.at_level(logging.INFO, logger='llm.app')", "text": "临时把指定 logger 的记录门槛调到 INFO，确保既能抓到目标日志，又不会把其他无关模块的杂音混进来。"},
                    {"target": "caplog.text 与 caplog.records", "text": "快速检查文字包含用 `caplog.text`；要精确检查日志级别、模块名或结构化字段时，可以遍历 `caplog.records`。"}
                ],
                "modify": [
                    {"change": "只断言确实产生了 WARNING 以上告警", "how": "检查 `any(r.levelname == 'WARNING' for r in caplog.records)`。"},
                    {"change": "检查某段逻辑没有打出任何 ERROR 日志", "how": "断言 `not [r for r in caplog.records if r.levelno >= logging.ERROR]`。"}
                ],
                "limits": "`caplog` 针对 Python 标准 `logging` 模块生效；如果项目用 `print()` 打印或第三方日志库未接入标准 `logging` 传播，需额外适配。"
            },
            "fixture-factory-client": {
                "title": "工厂式 Fixture：在同一个测试里按需造出多个不同配置的客户端",
                "goal": "普通 fixture 每次只能提供一个固定对象，但如果一条测试需要同时用到“翻译助手”和“摘要助手”两个不同人设的客户端，怎么办？本案例让 fixture 返回一个“制造函数（工厂）”，想造几个、传什么参数都随叫随到。",
                "result_summary": "测试运行退出码为 0，在单条用例内通过工厂成功创建并验证了 2 个不同人设的客户端。",
                "explain": [
                    {"target": "返回函数的工厂 Fixture", "text": "不直接 `return Client(...)`，而是 `return make_client`，把传参时机留给测试函数自己决定。"},
                    {"target": "同一用例多实例隔离", "text": "可以在一个测试里轻松构造两个角色、两个用户或两份不同配置的连接，互相不打架。"},
                    {"target": "搭配清理列表更安全", "text": "如果造出来的对象需要关闭连接，工厂可以把每个新对象记进列表，再用 `yield` 在测试结束后统一挨个 `close()`。"}
                ],
                "modify": [
                    {"change": "给工厂加上自动关闭清理逻辑", "how": "在 fixture 里建 `created = []`，每次制造完追加进去，函数末尾用 `yield make_client` 后遍历调用 `c.close()`。"},
                    {"change": "给工厂参数加上常用默认值", "how": "定义 `def make_client(role='assistant', temperature=0.0): ...`，常规测试可以少传参。"}
                ],
                "limits": "工厂函数本身应保持轻快；如果每个实例初始化都非常耗时（如启动容器），应优先考虑更高作用域（`module`/`session`）复用。"
            },
            "fixture-share-setup": {
                "title": "把重复的测试准备工作抽成 @pytest.fixture，多条用例自动注入复用",
                "goal": "如果有 20 条测试都要先初始化同一个假大模型客户端，每条函数里复制粘贴一遍不仅啰嗦，以后改构造函数还得改 20 处。本案例用 `@pytest.fixture` 定义一次准备逻辑，其他测试只需把 fixture 名字写进参数列表就能自动拿到干净实例。",
                "result_summary": "2 项测试全部通过，且每条测试都拿到了各自独立的 `FakeLLM` 实例（默认互不污染）。",
                "explain": [
                    {"target": "@pytest.fixture 按名注入", "text": "不用手动调用准备函数——只要测试函数的参数名和 fixture 函数名一致，pytest 就会在开跑前自动算好传给你。"},
                    {"target": "默认 function 作用域（隔离保护）", "text": "默认每跑一条测试函数都会重新创建一份全新的 `FakeLLM`，确保第一条测试的调用记录不会串到第二条里。"},
                    {"target": "离线可复现的假依赖", "text": "用内存假对象替代昂贵或不稳定的真实云端 API，让整个测试集在几百毫秒内稳定跑完。"}
                ],
                "modify": [
                    {"change": "改成整个文件共享同一份昂贵对象", "how": "把装饰器改成 `@pytest.fixture(scope='module')`，适合只读的模型权重或数据库连接池。"},
                    {"change": "让多个测试文件都能复用这个 fixture", "how": "把它挪到测试目录的 `conftest.py` 里，同目录及子目录的所有测试文件无需 `import` 就能直接用。"}
                ],
                "limits": "切到 `module` 或 `session` 共享作用域后，务必注意不要在某条测试里修改共享状态导致其他测试随机失败。"
            },
            "fixture-yield-teardown": {
                "title": "用 yield 写“有借有还”的测试夹具：哪怕测试失败也自动关闭清理",
                "goal": "测试里打开了数据库会话、临时服务器或网络连接，如果只管开不管关，跑久了会占满端口或锁死文件。本案例用 `yield` 把一个 fixture 拆成上下两半：上半段负责准备，下半段在测试结束后自动兜底清理。",
                "result_summary": "2 项测试全部通过，第二条测试验证了第一条测试结束后会话已被自动标记为 `closed`。",
                "explain": [
                    {"target": "yield 分割准备与清理", "text": "`yield session` 之前的代码在测试开始前执行，`yield` 之后的代码会在测试运行完毕后自动接管执行。"},
                    {"target": "失败也能兜底清理", "text": "就算测试函数中间断言失败抛出异常，pytest 依然会尽力执行 `yield` 后面的清理步骤，避免留下垃圾进程或未关句柄。"},
                    {"target": "比传统 setup/teardown 更清晰", "text": "准备和清理写在同一个函数里，上下文一目了然，省去来回翻找配对方法。"}
                ],
                "modify": [
                    {"change": "测试结束后清理临时输出文件", "how": "在 `yield` 之后删除或归档测试产生的临时日志，保持工作目录整洁。"},
                    {"change": "配合上下文管理器自动开关资源", "how": "直接在 fixture 里写 `with open_session() as s: yield s`，连手动 `close()` 都省了。"}
                ],
                "limits": "示例用第二条测试观察第一条的清理结果仅作教学演示；真实项目里每条测试必须彼此独立，不能依赖执行顺序。"
            },
            "marks-skip-xfail-custom": {
                "title": "给测试贴标签：跳过暂未就绪用例、标注已知缺陷，或只跑指定分组",
                "goal": "大项目里几百条测试，有的依赖外部密钥暂时跑不了，有的是已知待修 bug，有的跑一次要几分钟不想每次全跑。本案例演示 `skip`（跳过）、`xfail`（预期失败）和自定义标签 `@pytest.mark.llm` 的组合用法。",
                "result_summary": "全量运行清晰区分出 passed、skipped 与 xfailed；用 `-m llm` 过滤后只精准执行了 1 条目标用例。",
                "explain": [
                    {"target": "@pytest.mark.skip(reason=...)", "text": "明确跳过某条用例并在报告里写明原因，不把它算成红灯失败，适合缺少特定环境或未完成功能时使用。"},
                    {"target": "@pytest.mark.xfail", "text": "标记“目前已知会失败的 bug”：失败时记为 `xfailed` 不阻断 CI，一旦哪天悄悄修好了会提示 `xpassed`。"},
                    {"target": "-m llm 按标签筛选执行", "text": "给耗时的或调用大模型的测试贴上自定义标签，日常开发用 `-m 'not slow'` 秒跑单元测试，发版前再全量跑。"}
                ],
                "modify": [
                    {"change": "跳过所有耗时慢测试加速本地开发", "how": "命令行运行 `pytest -m 'not slow'`，只跑轻快的单元测试。"},
                    {"change": "按条件动态跳过（比如没配 API Key 时跳过）", "how": "改用 `@pytest.mark.skipif(not os.getenv('OPENAI_API_KEY'), reason='需要 API Key')`。"}
                ],
                "limits": "自定义标签（如 `llm`）必须先在 `pyproject.toml` 或 `pytest_configure` 里注册，否则会报警告；开启 `--strict-markers` 时未注册标签会直接报错。"
            },
            "monkeypatch-env-client": {
                "title": "用 monkeypatch 临时注入假密钥和假客户端，测完自动还原不留痕迹",
                "goal": "业务代码里读了 `os.environ['OPENAI_API_KEY']` 并调用 `get_client()` 连外网，测试时怎么既不改动真实系统环境变量、又不花钱联网？本案例用内置 `monkeypatch` 临时偷梁换柱，测试一结束自动恢复原状。",
                "result_summary": "1 项测试通过：全程不触网测通业务函数，退出用例后环境变量与原函数自动复原。",
                "explain": [
                    {"target": "monkeypatch.setenv('KEY', 'val')", "text": "只在当前这一条测试期间临时塞入一个环境变量；不管测试通过还是崩溃，结束后都会自动删掉或恢复旧值。"},
                    {"target": "monkeypatch.setattr(mod, 'get_client', ...)", "text": "临时把模块里的 `get_client` 函数替换成返回 `FakeClient` 的替身，让上层业务逻辑照常跑完而不发真实网络请求。"},
                    {"target": "告别手工保存与还原", "text": "相比手动改 `os.environ` 再写 `try/finally` 还原，monkeypatch 更干净，彻底避免污染后续测试。"}
                ],
                "modify": [
                    {"change": "测试“缺少 API Key 时能否友好报错”", "how": "用 `monkeypatch.delenv('OPENAI_API_KEY', raising=False)` 临时删掉密钥，再用 `pytest.raises(...)` 断言抛出预期提示。"},
                    {"change": "替换当前工作目录或系统路径", "how": "直接调用 `monkeypatch.chdir(tmp_path)`，把当前目录临时切进隔离沙盒。"}
                ],
                "limits": "如果业务代码在文件刚 `import` 时就把环境变量读进全局常量，事后 `setenv` 会来不及生效，需把读取逻辑改成函数内延迟读取。"
            },
            "parametrize-llm-prompts": {
                "title": "用 @pytest.mark.parametrize 一套代码批量测多组提示词输入",
                "goal": "你想测翻译、摘要、分类三种不同提示词是不是都能正常返回结果，但测试步骤一模一样，复制粘贴 3 个几乎相同的函数很难维护。本案例用参数化装饰器把数据表和验证逻辑拆开，一个函数自动展开成 3 条独立测试。",
                "result_summary": "1 个测试函数自动展开执行 3 组输入并全部通过（`3 passed`）。",
                "explain": [
                    {"target": "@pytest.mark.parametrize('task, prompt, expected', [...])", "text": "数据列表里有几行，pytest 就会自动生成几条独立用例分别运行，不用自己写 `for` 循环。"},
                    {"target": "独立报告不互相遮挡", "text": "如果用手写 `for` 循环，第 1 组挂了后面就全不跑了；参数化能让 3 组各自独立跑完，清楚告诉你具体哪一组失败。"},
                    {"target": "评测集驱动思维", "text": "把提示词和预期结果收拢成一张表，以后每发现一个线上坏案例，只需往表里加一行就能永久防回归。"}
                ],
                "modify": [
                    {"change": "把测试数据抽到外部 JSON/CSV 文件", "how": "在文件顶部 `json.loads(...)` 读取 `fixtures/prompts.json`，直接传给 `parametrize`，非程序员也能补充评测样例。"},
                    {"change": "组合两个维度做笛卡尔积全覆盖", "how": "在同一个测试函数上叠加两个 `@pytest.mark.parametrize`，自动测遍“所有模型 × 所有提示词”的组合。"}
                ],
                "limits": "本案例用确定性假模型演示测试结构；接入真实大模型做回归评测时，建议配合固定随机种子、录制响应或宽容语义打分。"
            },
            "parametrize-with-ids": {
                "title": "给多组参数化测试起直观的业务别名，报告里一眼看懂哪条挂了",
                "goal": "参数化用例传了长中文句子后，默认测试报告里的节点名常变成乱码或一串 Unicode 转义（如 `\\u4f60\\u597d`），排查极不直观。本案例用 `ids=` 给每组测试起短小清晰的业务名字，收集列表和失败报告立刻赏心悦目。",
                "result_summary": "测试收集清单清晰显示 `zh-hello`、`en-hello`、`empty` 三个可读名称，实际运行 3 项全部通过。",
                "explain": [
                    {"target": "ids=['zh-hello', 'en-hello', 'empty']", "text": "与参数行一一对应的短标签列表，让每条自动展开的用例拥有易读且稳定的名字。"},
                    {"target": "支持按别名精准单跑某一条", "text": "起好别名后，命令行可以用 `pytest -k zh-hello` 只重跑挂掉的那一组，调试效率翻倍。"},
                    {"target": "动态生成别名函数", "text": "如果用例有几十条不想手写列表，也可以把 `ids=` 传成一个小函数，自动从每条数据的 `case_id` 字段提取名字。"}
                ],
                "modify": [
                    {"change": "把别名和单行数据写在一起防错位", "how": "改用 `pytest.param('你好', True, id='zh-hello')`，数据和名字绑在一起，增删行时不会对错位。"},
                    {"change": "只看用例清单不实际执行", "how": "命令行加上 `--collect-only -q`，快速检查展开后的所有用例名字是否清晰。"}
                ],
                "limits": "`ids=` 只影响报告展示和 `-k` 过滤时的节点名称，完全不改变传给测试函数的参数值与断言逻辑。"
            },
            "tmp-path-golden-json": {
                "title": "用内置 tmp_path 临时目录读写评测黄金文件，测完不留任何垃圾文件",
                "goal": "测试文件导出、缓存写入或比对黄金快照（Golden File）时，直接往项目目录里写测试文件很容易把仓库弄脏、误提交进 Git。本案例用 pytest 内置的 `tmp_path` 夹具拿到专属临时目录，写完读回核对，测完由系统自动清理。",
                "result_summary": "1 项测试通过：在隔离临时目录完成黄金 JSON 写入与读回校验，项目仓库零污染。",
                "explain": [
                    {"target": "tmp_path 内置夹具", "text": "pytest 为每条测试自动分配一个独立的 `pathlib.Path` 临时文件夹，直接用 `tmp_path / 'golden.json'` 就能拼路径。"},
                    {"target": "天然支持并行且互不冲突", "text": "每条测试拿到的目录名字都唯一，哪怕开多进程同时跑测试也不会互相覆盖同名文件。"},
                    {"target": "黄金文件（Golden File）比对思路", "text": "把期望的标准输出存成 JSON 快照，每次代码改动后重新生成并与快照比对，能迅速发现细微的格式退化。"}
                ],
                "modify": [
                    {"change": "和仓库里提前提交好的真实黄金快照比对", "how": "用 `Path(__file__).parent / 'fixtures/golden.json'` 读取标准答案，与本次写入 `tmp_path` 的新文件逐字段对比。"},
                    {"change": "保留临时文件方便排查失败原因", "how": "pytest 默认会短暂保留最近几次运行的临时目录，可以在系统 `/tmp/pytest-of-...` 里打开检查实际写出的内容。"}
                ],
                "limits": "本案例演示的是临时目录的写入-读回闭环；真正的黄金快照回归测试需要把标准基准文件纳入版本控制并定期审阅更新。"
            }
        }
    },
    "software-dev/playwright": {
        "taxonomy": [
            {
                "id": "nav",
                "name": "打开网页与智能等待",
                "description": "用无头浏览器打开内联或本地网页，并自动等待异步加载出来的元素就绪。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["goto", "打开网页"], ["wait", "等待动态元素"]]
            },
            {
                "id": "interact",
                "name": "模拟点击、填表与稳健找元素",
                "description": "像真人一样点击按钮、输入文字，并用角色/文案定位器替代脆弱的 CSS 选择器。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["click", "点击按钮"], ["fill", "填写输入框"], ["locate", "按语义找元素"]]
            },
            {
                "id": "page-api",
                "name": "执行页面脚本与网页截图",
                "description": "在页面里直接跑一小段 JavaScript 读状态，或把当前画面保存成 PNG 截图。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["eval", "执行页面 JS"], ["shot", "保存网页截图"], ["download", "文件下载"]]
            },
            {
                "id": "network-context",
                "name": "拦截替换接口数据与注入 Cookie",
                "description": "不改后端也能固定前端依赖的接口返回值，或预先写入登录态 Cookie 跳过登录页。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["route", "拦截模拟接口"], ["cookie", "读写 Cookie 登录态"]]
            }
        ],
        "cases": {
            "click-button": {
                "title": "用无头浏览器打开页面并点击按钮，验证页面文字随之变化",
                "goal": "自动化测试或网页操作最基础的动作就是“点一下按钮，看看页面有没有按预期响应”。本案例用 Playwright 打开本地示例网页，点击 `#btn` 按钮，并确认结果区域 `#out` 变成了 `clicked`。",
                "result_summary": "点击按钮后 `#out` 区域成功更新为 `clicked` 并通过验证。",
                "explain": [
                    {"target": "page.click('#btn')", "text": "Playwright 点击前会自动等待按钮出现在页面上、可见且没有被动画遮挡，大幅减少传统 Selenium 常见的随机点空报错。"},
                    {"target": "无头浏览器（Headless）", "text": "默认在后台静默运行真实的 Chromium 引擎，不弹出窗口也能完整执行页面 JavaScript，适合服务器和自动化流水线。"},
                    {"target": "读回页面状态验收", "text": "点完按钮后读取 `#out` 的文本内容，形成“操作 → 观察结果”的完整自动化验收闭环。"}
                ],
                "modify": [
                    {"change": "改成双击或右键点击元素", "how": "把 `page.click('#btn')` 换成 `page.dblclick('#btn')` 或 `page.click('#btn', button='right')`。"},
                    {"change": "调试时想亲眼看到浏览器操作过程", "how": "启动浏览器时传 `chromium.launch(headless=False, slow_mo=300)`，就能弹出真窗口慢动作回放。"}
                ],
                "limits": "如果按钮被弹窗、加载遮罩或持续动画挡住，默认会等待直到超时；确认无碍时需先关弹窗或显式传 `force=True`。"
            },
            "context-cookies": {
                "title": "提前注入 Cookie 模拟已登录状态，并读回核对会话值",
                "goal": "自动化脚本如果每次都要从头输账号、过验证码登录会非常慢。本案例演示如何在打开网页前直接往浏览器上下文（`BrowserContext`）写入 `session` Cookie，并读回确认已生效。",
                "result_summary": "成功写入并在同源页面读回 `session=abc123` 的 Cookie 记录。",
                "explain": [
                    {"target": "BrowserContext 独立会话沙盒", "text": "每个 Context 就像一个独立的无痕浏览器窗口，彼此 Cookie 和本地存储完全隔离，非常适合并行跑多账号任务。"},
                    {"target": "context.add_cookies([...])", "text": "在 `page.goto()` 访问页面之前预先注入 Cookie（需指明归属的 `url` 或 `domain + path`），一打开网页就能带上登录态。"},
                    {"target": "context.cookies()", "text": "从浏览器内核直接读出当前上下文保存的所有 Cookie（包括页面 JS 看不到的 `HttpOnly` Cookie），方便校验或导出复用。"}
                ],
                "modify": [
                    {"change": "一键清空当前上下文所有登录态", "how": "调用 `context.clear_cookies()`，即可在不重启浏览器的情况下回到未登录状态。"},
                    {"change": "把登录态保存成文件供下次直接免登", "how": "登录后调用 `context.storage_state(path='auth.json')`，下次新建上下文传 `storage_state='auth.json'`。"}
                ],
                "limits": "注入的 Cookie 必须与目标页面域名/协议匹配；标记了 `HttpOnly` 的 Cookie 只能通过 `context.cookies()` 读取，页面内 `document.cookie` 看不到。"
            },
            "fill-input": {
                "title": "自动往网页输入框填写中文姓名，并读回核对输入值",
                "goal": "做自动填表、搜索查询或表单回归测试时，经常需要把文字稳妥地填进输入框。本案例用 `page.fill()` 给 `#name` 填入“张三”，再用 `input_value()` 确认输入框里的值准确无误。",
                "result_summary": "成功填入并从输入框读回 `value=张三`。",
                "explain": [
                    {"target": "page.fill('#name', '张三')", "text": "自动先清空输入框里原有的文字，再一次性填入新内容，并触发网页的 `input`/`change` 事件（兼容 React/Vue 表单）。"},
                    {"target": "locator.input_value()", "text": "专门读取 `<input>`/`<textarea>` 当前实际的值；注意不要用 `text_content()`，因为输入框的值不在标签正文中。"},
                    {"target": "原生支持中文与特殊字符", "text": "`fill` 直接设置值而不依赖系统输入法，填中文非常稳定且极快。"}
                ],
                "modify": [
                    {"change": "需要模拟真人逐字敲键盘（触发联想下拉框）", "how": "把 `fill` 换成 `page.locator('#name').press_sequentially('张三', delay=80)`。"},
                    {"change": "只清空输入框不填新内容", "how": "直接调用 `page.locator('#name').clear()`。"}
                ],
                "limits": "遇到富文本编辑器（`contenteditable` 区域）时，部分复杂编辑器需改用 `locator.click()` 后配合 `keyboard.type()` 或 `evaluate` 写入。"
            },
            "goto-data-url": {
                "title": "不搭服务器也能打开网页：用内联 data URL 读取标题与正文",
                "goal": "写最小复现用例或测试一段简单 HTML 时，专门起一个 Web 服务器太重了。本案例演示直接把一小段 HTML 拼成 `data:text/html` 网址交给 `page.goto()` 打开，并读取页面标题和一级标题文字。",
                "result_summary": "成功渲染内联 HTML 页面，准确读取出网页 `<title>` 和 `<h1>` 正文。",
                "explain": [
                    {"target": "page.goto('data:text/html;charset=utf-8,...')", "text": "把整段 HTML 直接放进网址里让浏览器渲染，不需要联网也不需要本地 HTTP 服务，写单元测试极方便。"},
                    {"target": "page.title() 与 locator('h1').text_content()", "text": "分别提取浏览器标签页标题和正文里的主标题文字，是最常见的页面加载成功校验。"},
                    {"target": "显式声明 charset=utf-8", "text": "内联 HTML 包含中文时务必加上 `;charset=utf-8`，否则浏览器默认编码可能导致中文乱码。"}
                ],
                "modify": [
                    {"change": "打开本地硬盘上已有的 HTML 文件", "how": "用 `page.goto(Path('demo.html').resolve().as_uri())` 转成标准 `file://` 地址打开。"},
                    {"change": "直接往空白页注入 HTML 字符串", "how": "也可以用 `page.set_content('<h1>你好</h1>')`，比手拼 `data:` URL 更省心。"}
                ],
                "limits": "运行前需已在本机安装 Playwright 的 Chromium 浏览器二进制（`python -m playwright install chromium`）；且 `data:` 网页没有真实域名源，部分涉及 Cookie/localStorage 的功能受限。"
            },
            "locator-text": {
                "title": "按“标题”“按钮”等用户可见语义找元素，比写死 CSS 更抗改版",
                "goal": "前端改个样式类名（如 `.btn-primary` 改成 `.btn-v2`），写死 CSS 选择器的脚本就全挂了。Playwright 主推按用户真正看到的角色和文字定位元素，本案例用 `get_by_role` 和 `get_by_text` 精准找到标题和按钮。",
                "result_summary": "准确找到唯一的页面标题（计数为 1）并确认目标按钮处于可见状态。",
                "explain": [
                    {"target": "page.get_by_role('heading', ...)", "text": "按网页无障碍角色（标题、按钮、链接、输入框等）定位元素，贴近真实用户视角，页面换皮肤也不容易失效。"},
                    {"target": "page.get_by_text(...)", "text": "直接按屏幕上显示的文字找元素，写出来的自动化脚本像自然语言一样好读。"},
                    {"target": "Locator 惰性定位与自动等待", "text": "Locator 不是一次性拍死的快照，每次操作都会重新查找并等待元素就绪，天然抗衡现代前端框架的频繁重渲染。"}
                ],
                "modify": [
                    {"change": "防止模糊匹配误点到相似文字按钮", "how": "加上精确匹配参数：`page.get_by_text('点我', exact=True)`。"},
                    {"change": "在长列表里定位特定卡片里的按钮", "how": "链式缩小范围：`page.locator('.card').filter(has_text='VIP').get_by_role('button')`。"}
                ],
                "limits": "如果页面上有多个相同文案的按钮，直接操作会报“严格模式命中多个元素”错误，需通过 `.filter()`、`.first` 或 `.nth(i)` 明确消歧。"
            },
            "page-evaluate": {
                "title": "在浏览器页面内部执行一段 JavaScript，把结果带回 Python",
                "goal": "有时候你需要读取网页自定义属性（如 `data-x`）、浏览器窗口尺寸或前端全局状态，这些光靠点按钮拿不到。本案例用 `page.evaluate()` 在页面上下文里跑一小段 JS，算出翻倍结果后无缝传回 Python 变量。",
                "result_summary": "成功读取页面元素的 `data-x` 属性并在 JS 内翻倍，Python 端收到整数 `doubled=14`。",
                "explain": [
                    {"target": "page.evaluate('() => ...')", "text": "把一段 JavaScript 函数直接送进当前网页的运行环境里执行，能访问完整的 `window`、`document` 和 DOM 树。"},
                    {"target": "自动跨语言数据转换", "text": "JS 返回的数字、字符串、数组和普通对象会自动序列化成对应的 Python `int`/`str`/`list`/`dict`。"},
                    {"target": "从 Python 向 JS 安全传参", "text": "不要手拼字符串插值（容易被引号搞坏），而是把参数作为第二个参数传给 `evaluate('(n) => n + 1', 41)`。"}
                ],
                "modify": [
                    {"change": "把 Python 数据传进页面里计算或写入", "how": "写成 `page.evaluate('({a, b}) => a + b', {'a': 10, 'b': 32})`（多个参数打包成一个字典传入）。"},
                    {"change": "一次性抓取页面上所有链接地址", "how": "运行 `page.evaluate('() => Array.from(document.querySelectorAll(\"a\")).map(a => a.href)')`。"}
                ],
                "limits": "`evaluate` 的返回值必须能被 JSON 序列化，不能直接把浏览器的 DOM 元素节点或函数对象返回给 Python（需要引用元素请用 `Locator`）。"
            },
            "route-mock": {
                "title": "拦截浏览器发出的 API 请求并返回假数据，不连真后端也能测前端",
                "goal": "前端页面加载时会发 `/api/ping` 找后端要数据；如果后端还没开发好、或者你想稳定测试“接口返回异常时页面怎么提示”，可以用 Playwright 的路由拦截（`page.route`）直接替浏览器造一份假响应。",
                "result_summary": "浏览器请求 `/api/ping` 被成功拦截并收到假 JSON，页面据此把结果更新为 `msg=pong`。",
                "explain": [
                    {"target": "page.route('**/api/ping', handler)", "text": "在浏览器发出网络请求前设一道关卡，凡是网址匹配 `/api/ping` 的请求都会交给你写的处理函数。"},
                    {"target": "route.fulfill(status=200, json={...})", "text": "直接原地回给页面一份预设的 HTTP 状态码和 JSON，请求根本不会发到真实服务器，又快又 100% 稳定。"},
                    {"target": "前后端解耦验收", "text": "非常适合在 CI 里稳定验收复杂前端交互，或者复现生产环境里偶发的 500 报错画面。"}
                ],
                "modify": [
                    {"change": "放行请求但只偷偷改掉返回里的某个字段", "how": "在 handler 里先 `resp = route.fetch()` 拿到真实响应，改完 JSON 再 `route.fulfill(response=resp, json=modified)`。"},
                    {"change": "屏蔽图片和字体加载大幅提速爬虫", "how": "拦截 `**/*.{png,jpg,woff2}` 并调用 `route.abort()`，省带宽又提速。"}
                ],
                "limits": "URL 匹配模式（如 `**/api/ping`）必须覆盖页面实际发出的请求路径，且 `page.route()` 要在触发该请求的 `goto` 或点击之前注册好。"
            },
            "screenshot-tmp": {
                "title": "把网页渲染画面保存成 PNG 截图，用于巡检存档或视觉排查",
                "goal": "无头浏览器在后台跑定时巡检或抓取时，出错了看不到屏幕怎么办？拍一张当前网页截图是最直观的留证方式。本案例打开页面并把截图保存到临时目录，校验生成的 PNG 文件有效且非空。",
                "result_summary": "成功在临时目录生成大于 100 字节的有效 PNG 截图文件。",
                "explain": [
                    {"target": "page.screenshot(path=...)", "text": "把当前浏览器可视区域的真实渲染画面编码保存为 PNG（或 JPEG）图片文件。"},
                    {"target": "TemporaryDirectory 安全存放", "text": "示例用标准库临时目录存放测试产物，跑完自动回收，不把测试图片散落到项目文件夹里。"},
                    {"target": "视觉回归与现场留证", "text": "自动化测试失败时在 `except` 里顺手拍一张图，排查为什么找不到按钮会轻松十倍。"}
                ],
                "modify": [
                    {"change": "截取包含滚动条以下的整张长网页", "how": "加上参数 `page.screenshot(path='full.png', full_page=True)`。"},
                    {"change": "只精准截取某张图表或弹窗区域", "how": "改用定位器截图：`page.locator('#chart').screenshot(path='chart.png')`。"}
                ],
                "limits": "不同操作系统安装的系统字体、抗锯齿效果以及页面动画时机都会导致截图存在细微像素差异，做像素级比对时需设置容差并禁用动画。"
            },
            "wait-for-selector": {
                "title": "聪明等待动态加载出来的元素，彻底告别不靠谱的 time.sleep",
                "goal": "现代网页里很多内容是接口返回后延迟几百毫秒才画出来的；写死 `time.sleep(3)` 既浪费时间又可能在网慢时依然报错。本案例演示等待 200ms 后才出现的 `#late` 节点，一出现就立刻读取文本“就绪”。",
                "result_summary": "无需死等固定秒数，在 `#late` 出现后立即捕获并读出 `text=就绪`。",
                "explain": [
                    {"target": "page.wait_for_selector('#late')", "text": "持续监听页面 DOM 变化，只要目标节点一出现并可见就立刻往下走，通常比写死 `sleep` 快得多也稳得多。"},
                    {"target": "可配置的 timeout 上限", "text": "默认等待 30 秒，也可以单独传 `timeout=5000`（单位毫秒），超时未出现就立刻抛出清晰异常，不会无限死等。"},
                    {"target": "与 Locator 自动等待配合", "text": "日常点击或取文本时，直接用 `page.locator('#late').text_content()` 其实已内置了同样的自动等待机制。"}
                ],
                "modify": [
                    {"change": "等待“加载中...”转圈动画消失后再继续", "how": "传入状态参数：`page.wait_for_selector('.spinner', state='hidden')` 或 `state='detached'`。"},
                    {"change": "使用更现代的 Locator 写法等待", "how": "改写为 `page.locator('#late').wait_for(state='visible', timeout=5000)`。"}
                ],
                "limits": "如果页面接口挂了导致元素永远不会出现，超过 `timeout` 后会抛出 `TimeoutError`，需在自动化脚本里做好重试或截图留证。"
            }
        }
    },
    "software-dev/streamlit": {
        "taxonomy": [
            {
                "id": "display",
                "name": "展示文字、表格、图表与多栏排版",
                "description": "不用写一行 HTML/CSS，用纯 Python 搭出带标题、交互表格、折线图、分栏和标签页的数据看板。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["text", "标题与正文"], ["table", "交互数据表"], ["chart", "内置快捷图表"], ["layout", "分栏与标签页排版"]]
            },
            {
                "id": "interact",
                "name": "滑块、表单、侧栏导航与记忆状态",
                "description": "给页面加上滑块、批量提交表单和左侧导航栏，并用 session_state 记住用户的选择。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["widgets", "控件与状态记忆"], ["form", "批量提交表单"], ["sidebar", "左侧导航栏"]]
            },
            {
                "id": "dataflow",
                "name": "结果缓存提速与文件上传",
                "description": "把耗时计算和读大表结果缓存起来免得每次点按钮都重算，并支持用户上传 CSV 表格。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["cache", "计算结果缓存"], ["upload", "上传 CSV 文件"]]
            }
        ],
        "cases": {
            "cache-data": {
                "title": "用 @st.cache_data 缓存耗时计算结果，避免用户每点一下控件就全盘重算",
                "goal": "Streamlit 有一个重要机制：用户每拨一下滑块或改一下数字，整个脚本都会从头重新跑一遍。如果里面有读大表或跑模型的耗时函数，页面会卡得没法用。本案例用 `@st.cache_data` 把相同输入的结果存进缓存，秒级响应。",
                "result_summary": "修改数字输入框触发页面重跑时，`heavy(n)` 命中缓存并无异常稳定展示结果。",
                "explain": [
                    {"target": "@st.cache_data", "text": "给读取数据或计算结果的函数贴上缓存标签：只要传入参数 `n` 没变，下次页面重跑就直接交出缓存副本，不重新算。"},
                    {"target": "理解 Streamlit 的整页重跑（Rerun）", "text": "任何交互控件的值改变都会触发脚本自上而下重新执行；缓存就是把“慢步骤”隔离在重跑之外的关键武器。"},
                    {"target": "自动返回安全副本", "text": "`cache_data` 会把缓存的表格/字典深拷贝一份给当前用户，防止某个用户改数据影响了别人。"}
                ],
                "modify": [
                    {"change": "给缓存加上过期时间（如每 60 秒自动刷新一次）", "how": "把装饰器改成 `@st.cache_data(ttl=60)`，适合定时拉取最新接口或数据库报表。"},
                    {"change": "缓存数据库连接池或 AI 模型对象", "how": "这类不能拷贝的全局共享资源要改用 `@st.cache_resource` 而不是 `cache_data`。"}
                ],
                "limits": "传给 `@st.cache_data` 的函数参数必须可哈希（如数字、字符串、DataFrame）；如果传入自定义复杂对象，需在参数名前加下划线（`_obj`）跳过哈希或自定义 `hash_funcs`。"
            },
            "columns-layout": {
                "title": "用 st.columns 做左右并排分栏，展示核心业务指标卡",
                "goal": "默认情况下 Streamlit 组件都是从上到下竖着排一长条，看核心数据时很浪费屏幕宽度。本案例用 `st.columns(2)` 把页面切成左右两栏，并排摆放两个带涨跌幅的 `st.metric` 数据指标卡。",
                "result_summary": "成功在同一行左右并排渲染出 2 张清晰的指标卡（`metric`）。",
                "explain": [
                    {"target": "col1, col2 = st.columns(2)", "text": "把当前区域等宽切成两列并返回两个容器对象；往哪个容器里写组件，它就会出现在那一列。"},
                    {"target": "st.metric(label, value, delta)", "text": "专门用来展示 KPI 看板数字的卡片组件，自带大字号数值和红绿涨跌箭头，做数据大屏极其省事。"},
                    {"target": "支持自定义宽度比例", "text": "除了传整数等分，还可以传比例列表（如 `st.columns([2, 1])`）做出左宽右窄的主次布局。"}
                ],
                "modify": [
                    {"change": "改成三列或四列顶部 KPI 概览栏", "how": "把 `st.columns(2)` 改成 `st.columns(3)` 或 `st.columns(4)`，在每列放入一个 `metric`。"},
                    {"change": "用 with 语句块往同一栏里塞多个元素", "how": "写 `with col1: st.metric(...); st.caption('较上周提升')`，把相关组件整整齐齐归在同一栏。"}
                ],
                "limits": "在手机等窄屏幕上，分栏会自动折叠成上下堆叠显示；单行超过 4–5 列在普通笔记本屏幕上会显得拥挤。"
            },
            "dataframe-display": {
                "title": "用 st.dataframe 把 pandas 表格变成支持排序、搜索和全屏的交互表",
                "goal": "在终端里打印表格又窄又不能点，而 Streamlit 只需一行 `st.dataframe(df)` 就能把 pandas 数据表渲染成网页交互表格，自带点表头排序、复制单元格、全屏展开和一键下载 CSV。",
                "result_summary": "页面成功渲染包含 2 行销售数据的交互式表格组件。",
                "explain": [
                    {"target": "st.dataframe(df)", "text": "接收 pandas DataFrame、字典或列表，自动生成可滚动、可排序、可搜索的现代网页表格。"},
                    {"target": "与 st.table 的区别", "text": "`st.table` 是写死的静态表格（不能排序滚动，适合极小汇总）；日常看数据优先用 `st.dataframe`。"},
                    {"target": "AppTest 自动化验证", "text": "示例通过 Streamlit 官方 `AppTest` 在无浏览器环境下直接断言表格行数和内容，确保数据看板改代码不翻车。"}
                ],
                "modify": [
                    {"change": "增加一列毛利并铺满整个容器宽度", "how": "给 DataFrame 加上 `df['profit'] = ...`，调用时传 `st.dataframe(df, use_container_width=True, hide_index=True)` 隐藏左侧行号。"},
                    {"change": "让用户直接在网页上双击修改单元格", "how": "把 `st.dataframe(df)` 换成 `edited = st.data_editor(df)`，瞬间变成可编辑的在线表格。"}
                ],
                "limits": "一次性塞进几十万行超大表到前端会拖慢浏览器渲染；大数据集建议先在后端筛选分页或聚合后再展示。"
            },
            "file-uploader-mock": {
                "title": "给数据应用加一个 CSV 上传框，并用 AppTest 离线测通上传解析流程",
                "goal": "很多内部小工具的核心流程就是“同事拖进一张 Excel/CSV 报表 → 页面自动清洗出图”。本案例演示用 `st.file_uploader` 接收上传的 CSV 并直接读成 pandas 表格，同时展示如何用 `AppTest` 自动化模拟文件上传。",
                "result_summary": "模拟注入 CSV 字节后上传组件成功解析为 DataFrame 并通过断言。",
                "explain": [
                    {"target": "st.file_uploader(..., type=['csv'])", "text": "在页面画出一个支持拖拽和点击选文件的上传框，通过 `type` 限制只允许选指定后缀的文件。"},
                    {"target": "返回类文件对象（UploadedFile）", "text": "用户还没选文件时返回 `None`（务必先做 `if uploaded is not None:` 判断）；选完后可直接传给 `pd.read_csv(uploaded)` 读取。"},
                    {"target": "AppTest 模拟上传测试", "text": "不用手动打开浏览器点选文件，测试脚本里用代码注入字节就能自动化验收整个上传解析逻辑。"}
                ],
                "modify": [
                    {"change": "改成支持上传 Excel（.xlsx）表格", "how": "把 `type=['csv']` 改成 `type=['xlsx']`，读取时改用 `pd.read_excel(uploaded)`（需安装 `openpyxl`）。"},
                    {"change": "允许一次拖入多份报表批量合并", "how": "加上 `accept_multiple_files=True`，返回值会变成文件列表，循环读取后 `pd.concat` 合并。"}
                ],
                "limits": "真实浏览器使用需用户手动拖拽选择文件，且默认单文件上传上限为 200 MB（可通过 `server.maxUploadSize` 配置调整）。"
            },
            "form-submit": {
                "title": "用 st.form 把多个输入框打包成表单，点“提交”后才统一运行",
                "goal": "平时在 Streamlit 里每打一个字或每调一个滑块，整个页面就会重跑一次；如果表单里有 5 个输入框，填一半页面就疯狂刷新非常恼人。本案例用 `st.form` 把姓名和分数框打包，等用户点提交按钮后才一次性校验并显示成功提示。",
                "result_summary": "填写姓名 `Lin` 和分数并点击提交按钮后，页面成功弹出包含 `Lin` 的绿色成功提示（`st.success`）。",
                "explain": [
                    {"target": "with st.form('...'):", "text": "把放进 `with` 块里的所有输入框暂时“按住不动”，用户填写期间绝不触发页面重跑。"},
                    {"target": "st.form_submit_button('提交')", "text": "每个表单必须配一个专属提交按钮；只有点下它时，刚才填的所有值才会一起送回 Python 逻辑处理。"},
                    {"target": "st.success / st.error 状态反馈", "text": "提交后用自带配色条幅清晰告知用户“已保存成功”或“哪里填错了”，交互体验完整。"}
                ],
                "modify": [
                    {"change": "提交前加上业务校验（如分数不能超过 100）", "how": "在 `if submitted:` 里加判断：`if score > 100: st.error('分数不能超过 100')` 并 `st.stop()`。"},
                    {"change": "提交成功后自动清空表单方便录下一条", "how": "在 `st.form('entry', clear_on_submit=True)` 打开提交后自动清空开关。"}
                ],
                "limits": "`st.form` 内部的控件无法在提交前互相联动（例如选了省份立刻刷新城市下拉框）；需要实时联动的控件应放在表单外面。"
            },
            "line-chart": {
                "title": "一行代码画出带悬浮提示和缩放功能的折线图（st.line_chart）",
                "goal": "做快速数据探索或内部日报时，不想写几十行 matplotlib 调坐标轴和配色。本案例把时间序列表格直接喂给 `st.line_chart`，一行代码就能在网页上画出支持鼠标悬停看数值、拖拽缩放的折线图。",
                "result_summary": "内置折线图组件渲染成功且无任何异常。",
                "explain": [
                    {"target": "st.line_chart(df)", "text": "Streamlit 内置的高层快捷画图函数（底层基于 Altair/Vega-Lite），自动把表格索引当横轴、数值列当纵轴。"},
                    {"target": "自带交互能力", "text": "不用写额外配置，生成的图表天生支持鼠标悬停显示精确坐标、滚轮缩放以及右上角导出 PNG。"},
                    {"target": "同系列快捷图家族", "text": "把函数名换成 `st.bar_chart` 或 `st.area_chart`，用完全一样的数据格式就能秒切柱状图或面积图。"}
                ],
                "modify": [
                    {"change": "在同一张图里对比多条曲线（如销售额 vs 成本）", "how": "在 DataFrame 里多加一列数值，或者显式传 `st.line_chart(df, x='day', y=['sales', 'cost'])`。"},
                    {"change": "需要更复杂的双 Y 轴、漏斗图或地图", "how": "改用 `st.plotly_chart(fig, use_container_width=True)` 或 `st.altair_chart(chart)` 嵌入专业图表。"}
                ],
                "limits": "`st.line_chart` 主打“零配置够用”，对精细排版（如双纵轴、自定义注释箭头）的定制能力有限，复杂图表建议用 Plotly。"
            },
            "sidebar-controls": {
                "title": "把筛选器和页面切换收进左侧边栏（st.sidebar），让主画面更清爽",
                "goal": "当你的工具既有筛选条件又有图表表格时，全堆在主区域会显得杂乱。本案例用 `st.sidebar` 把下拉菜单放到页面左侧固定边栏，选不同选项时右侧主内容区立刻切换对应文案。",
                "result_summary": "在左侧栏选择「明细」后，主区域成功切换并显示对应内容。",
                "explain": [
                    {"target": "st.sidebar 容器", "text": "Streamlit 自带的左侧可折叠抽屉区，最适合放全局导航菜单、日期范围筛选器和模型参数设置。"},
                    {"target": "st.sidebar.selectbox(...)", "text": "直接在侧栏里放置下拉选择器，返回值就是用户当前选中的那一项文字，写 `if page == '明细':` 就能切换视图。"},
                    {"target": "with st.sidebar: 批量归组", "text": "如果侧栏要放五六个控件，用 `with st.sidebar:` 包起来比每行都写 `st.sidebar.` 更整洁。"}
                ],
                "modify": [
                    {"change": "把下拉框改成平铺的单选圆点（选项少时更直观）", "how": "把 `st.sidebar.selectbox(...)` 换成 `st.sidebar.radio('页面', ['概览', '明细'])`。"},
                    {"change": "在侧栏加一个“重置筛选”按钮", "how": "在侧栏底部放一个 `st.button('重置')`，点击时清空对应的 `session_state` 键。"}
                ],
                "limits": "在手机或窄窗口下侧栏会自动收起隐藏（需要点左上角箭头展开）；多页面大型应用还可以使用 Streamlit 原生的 `st.navigation` 多页路由。"
            },
            "slider-session-state": {
                "title": "把滑块绑到 st.session_state，让页面刷新后依然记住用户设定的参数",
                "goal": "由于 Streamlit 每次交互都会从头重跑脚本，普通局部变量一刷新就归零了。本案例把滑块绑定到 `st.session_state`（会话级记忆字典），拖动滑块后状态被稳稳记住并实时驱动下游计算。",
                "result_summary": "滑块调整到 `factor=3` 后，状态成功保存在 `session_state` 中并驱动计算结果更新。",
                "explain": [
                    {"target": "st.session_state 会话记忆字典", "text": "属于当前浏览器标签页的持久字典，只要不关闭网页，里面的键值在无数次页面重跑之间都会一直保留。"},
                    {"target": "key='factor' 双向绑定", "text": "给 `st.slider(..., key='factor')` 起一个 `key`，用户拖动滑块时值会自动同步进 `st.session_state['factor']`，无需手动赋值。"},
                    {"target": "适合跨步骤保存状态", "text": "聊天记录、当前翻到第几页、登录用户信息等跨刷新不能丢的数据，全都要放进 `session_state`。"}
                ],
                "modify": [
                    {"change": "修改滑块初始默认值和步长", "how": "调整 `st.slider('倍率', min_value=1, max_value=10, value=2, step=1, key='factor')`。"},
                    {"change": "用按钮一键把倍率加 1", "how": "通过按钮回调 `on_click` 修改 `st.session_state['factor'] += 1`，实现按钮与滑块双向联动。"}
                ],
                "limits": "不同控件的 `key` 在同一页内不能重复，且刷新浏览器（F5）会重置整个 `session_state`；需要跨刷新持久化的数据需存数据库或 URL 参数（`st.query_params`）。"
            },
            "tabs-panels": {
                "title": "用 st.tabs 把内容收进多标签页，一屏装下多个视图不显拥挤",
                "goal": "做数据分析看板时，经常既想放“图表总览”，又想放“原始明细表”和“参数说明”，全平铺在一页要滚很久。本案例用 `st.tabs(['A', 'B'])` 创建顶部切换标签页，把不同内容分门别类装进各自面板。",
                "result_summary": "成功构建包含 A、B 两个独立内容面板的标签页组件。",
                "explain": [
                    {"target": "tab_a, tab_b = st.tabs(['A', 'B'])", "text": "一次性创建多个切换标签，返回对应数量的上下文容器，结构清晰直观。"},
                    {"target": "with tab_a: 独立填充内容", "text": "在各自的 `with` 块里可以自由放文字、图表、表格甚至分栏，切换标签时瞬间响应。"},
                    {"target": "降低首屏信息过载", "text": "把高频核心结论放进第一个标签，把次要明细放进后续标签，让看板既全面又干净。"}
                ],
                "modify": [
                    {"change": "扩充成“总览 / 明细 / 导出”三个业务标签", "how": "改成 `t1, t2, t3 = st.tabs(['总览', '明细', '导出'])`，在第三个标签里放 `st.download_button`。"},
                    {"change": "在标签名字里加图标增强辨识度", "how": "直接传入带表情或图标的名字，如 `st.tabs(['📊 趋势图', '📄 原始表'])`。"}
                ],
                "limits": "所有标签页里的 Python 代码在页面加载时都会一并执行（不是点到才算），因此耗时计算仍需配合 `@st.cache_data`；此外 `AppTest` 对交互切换标签的覆盖较有限。"
            },
            "title-write": {
                "title": "三行代码搭出第一个 Streamlit 网页：渲染标题与正文并自动验收",
                "goal": "这是用 Streamlit 把 Python 脚本变成网页应用的最小起点：用 `st.title` 放主标题、`st.write` 放中文正文，并演示如何用官方 `AppTest` 不用启动浏览器就能自动断言页面标题正确。",
                "result_summary": "页面成功渲染出「演示标题」与中文正文，并通过 `AppTest` 标题断言。",
                "explain": [
                    {"target": "st.title(...) 与 st.write(...)", "text": "`st.title` 渲染大号主标题；`st.write` 是 Streamlit 的“万能输出函数”，传文字、Markdown、字典、表格甚至图表都能自动漂亮排版。"},
                    {"target": "AppTest.from_function(...)", "text": "Streamlit 官方自带的无浏览器测试引擎，可以直接在单元测试里跑完页面脚本并检查 `at.title[0].value` 等组件状态。"},
                    {"target": "零前端门槛起步", "text": "本地开发时只需在终端跑 `streamlit run app.py`，保存代码网页就会自动热更新。"}
                ],
                "modify": [
                    {"change": "增加副标题、说明小字和提示横幅", "how": "继续追加 `st.subheader('模块一')`、`st.caption('数据更新于今日')` 或 `st.info('提示内容')`。"},
                    {"change": "在正文里直接写 Markdown 加粗与列表", "how": "直接传给 `st.write('**重点**：支持 *斜体*、列表和公式')` 或使用 `st.markdown(...)`。"}
                ],
                "limits": "`AppTest` 非常适合快速验收 Python 逻辑和控件状态，但不渲染真实浏览器像素，涉及 CSS 样式或前端布局问题仍需在真实浏览器里检查。"
            }
        }
    }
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

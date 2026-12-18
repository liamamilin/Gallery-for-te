#!/usr/bin/env python3
"""Wave 2G upgrade: eval-observability (opentelemetry, ragas) + ai-ml-engineering (diffusers, librosa, opencv-python)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES: dict[str, dict] = {
    "eval-observability/opentelemetry": {
        "taxonomy": [
            {
                "id": "traces",
                "name": "分布式链路追踪（Trace 与 Span）",
                "description": "把一次复杂请求拆成父子嵌套的时间段（Span），并在上面挂业务属性与瞬时事件，方便定位哪一步最慢或出错。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["nested", "父子嵌套 Span"],
                    ["attr", "写属性与事件打点"],
                ],
            },
            {
                "id": "metrics",
                "name": "统计运行指标（计数器与延迟分布）",
                "description": "用 Counter 累计请求次数，用 Histogram 记录接口延迟分布，周期性输出到控制台或监控后端。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["counter", "计数器（Counter）"],
                    ["hist", "延迟直方图（Histogram）"],
                ],
            },
            {
                "id": "http",
                "name": "给 HTTP 请求与大模型调用手工埋点",
                "description": "不装任何自动探针插件，直接手工给一次 HTTP GET 请求或类 LLM 补全调用包上标准 Span 和规范属性。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["http", "HTTP 客户端埋点"],
                    ["llm", "大模型补全埋点"],
                ],
            },
            {
                "id": "context",
                "name": "跨步骤传递上下文行李（Baggage）",
                "description": "把租户 ID、用户标识等公共信息放进 `Baggage` 上下文里一路透传，不用在每个函数的参数列表里层层手传。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["baggage", "Baggage 上下文透传"],
                ],
            },
            {
                "id": "common",
                "name": "初始化追踪底座与控制台输出",
                "description": "零外部监控服务器即可上手：配置 `TracerProvider` 与 `ConsoleSpanExporter`，把追踪数据直接打印在终端里看。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["setup", "初始化与控制台导出"],
                ],
            },
        ],
        "cases": {
            "provider-console-setup": {
                "title": "零服务器起步：初始化 TracerProvider，把追踪 Span 直接打到控制台",
                "goal": "很多人一听 OpenTelemetry 就觉得必须先搭 Jaeger、Grafana、Collector 一大堆基础设施。其实本地开发只需配一个 `TracerProvider` 接 `ConsoleSpanExporter`，不连任何外部服务，跑完立刻就能在终端看到完整的 JSON 追踪记录。",
                "result_summary": "初始化 `TracerProvider` 与控制台导出器，创建 `bootstrap` Span 并写入 `ok=True`，执行 `force_flush()` 后在终端输出完整 Span JSON。",
                "explain": [
                    {
                        "target": "TracerProvider + SimpleSpanProcessor + ConsoleSpanExporter",
                        "text": "`Provider` 是总开关，`Processor` 负责决定什么时候发送（`SimpleSpanProcessor` 同步立刻发，适合本地调试），`Exporter` 负责发往哪里（控制台打印最直观）。",
                    },
                    {
                        "target": "with tracer.start_as_current_span('bootstrap') as span:",
                        "text": "用 `with` 上下文开一个 Span，进入时自动记下开始时间戳，离开时自动记下结束时间并触发导出，哪怕中间抛异常也能正常收口。",
                    },
                    {
                        "target": "provider.force_flush() 防止短脚本丢最后一条",
                        "text": "命令行脚本跑完立刻退出前调用 `force_flush()`，确保缓冲区里所有 Span 都完整打印/发送出去。",
                    },
                ],
                "modify": [
                    {
                        "change": "上线生产环境时对接 Jaeger / Tempo / Datadog 等 OTLP 后端",
                        "how": "把 `SimpleSpanProcessor(ConsoleSpanExporter())` 换成 `BatchSpanProcessor(OTLPSpanExporter(endpoint='http://collector:4318/v1/traces'))`，业务埋点代码一行不用改。",
                    },
                    {
                        "change": "给服务起个辨识度高的 `service.name`（在监控面板里一眼认出）",
                        "how": "构造 Provider 时传入 `Resource.create({'service.name': 'rag-api', 'service.version': '1.0.0'})`。",
                    },
                ],
                "limits": "`ConsoleSpanExporter` + `SimpleSpanProcessor` 仅供本地学习与调试使用；生产环境直接打控制台会刷屏且同步阻塞，务必切换为 `BatchSpanProcessor` + `OTLPSpanExporter`。",
            },
            "nested-parent-child-spans": {
                "title": "父子嵌套 Span 自动共享同一 trace_id，串联完整调用树",
                "goal": "一个接口内部依次调了数据库和缓存，怎么让监控系统知道它们属于“同一次用户请求”的子步骤？只要在 `parent` 的 `with` 块里面再开一个 `child` Span，OpenTelemetry 会自动继承同一个 `trace_id` 并记下 `parent_span_id`。",
                "result_summary": "在 `parent` Span 内嵌套创建 `child` Span，控制台导出并断言两者的 `trace_id` 完全一致且存在父子关系。",
                "explain": [
                    {
                        "target": "start_as_current_span() 自动维护当前活跃上下文",
                        "text": "底层用 Python 的 `contextvars` 悄悄记住“当前正在跑哪个 Span”；内层再调 `start_as_current_span('child')` 时会自动认外层当爸爸，完全不用手传 `parent` 对象。",
                    },
                    {
                        "target": "同一条链路共享 trace_id，每个步骤有独立 span_id",
                        "text": "排查慢请求时，拿 `trace_id` 一搜就能把整棵调用树全部捞出来，父子缩进和耗时占比一目了然。",
                    },
                    {
                        "target": "跨函数调用照样自动串联",
                        "text": "即使 `child` 写在另一个模块的子函数里，只要是在 `parent` 的 `with` 块内部被调用的，同样会自动挂到父 Span 下面。",
                    },
                ],
                "modify": [
                    {
                        "change": "在业务日志里顺手打印当前 `trace_id`，把日志和链路打通",
                        "how": "调用 `format(span.get_span_context().trace_id, '032x')` 拿到 32 位十六进制 Trace ID 写进日志前缀。",
                    },
                    {
                        "change": "并列记录两个兄弟步骤（如先检索再重排）",
                        "how": "在 `parent` 的 `with` 块内先后写两个平级的 `with tracer.start_as_current_span('retrieve'):` 和 `with tracer.start_as_current_span('rerank'):`。",
                    },
                ],
                "limits": "脚本结束前需调用 `provider.force_flush()` 才能确保控制台完整打印所有 Span；如果手动把子任务丢给新线程（`threading.Thread`），需显式传递 `context.get_current()` 才能保住父子关系。",
            },
            "span-attributes-and-events": {
                "title": "给 Span 贴键值对属性（Attributes）和关键时刻打点（Events）",
                "goal": "光知道一个 `work` Span 耗时 200ms 还不够排障，你还想知道“它请求了哪个路径、状态码是多少、中间哪一毫秒发生了重试”。用 `set_attribute()` 贴查询标签，用 `add_event()` 在时间轴上打里程碑点，现场信息立刻丰满。",
                "result_summary": "在 `work` Span 上写入 `http.method='GET'` 等属性并调用 `add_event()` 记录瞬时事件，控制台输出清晰可见。",
                "explain": [
                    {
                        "target": "span.set_attribute('http.method', 'GET')",
                        "text": "属性是贴在整条 Span 上的结构化标签，监控看板支持按属性筛选和聚合（比如只搜 `http.status_code >= 500` 的慢请求）。",
                    },
                    {
                        "target": "span.add_event('cache_miss', {'key': '...'})",
                        "text": "Event 是附着在 Span 内部某个精确时间点上的小日志条（带微秒级时间戳），适合记重试触发、缓存未命中、拿到首字节等瞬间状态。",
                    },
                    {
                        "target": "遵循官方语义约定（Semantic Conventions）",
                        "text": "像 `http.method`、`http.status_code` 这类标准键名，各家监控看板（Jaeger/Datadog/Grafana）都能自动识别并渲染专属图表。",
                    },
                ],
                "modify": [
                    {
                        "change": "一次性写入多个属性而不是写一堆 `set_attribute`",
                        "how": "使用 `span.set_attributes({'http.method': 'GET', 'user.tier': 'pro', 'retry.count': 1})`。",
                    },
                    {
                        "change": "在 Span 里自动记录异常堆栈并标记失败状态",
                        "how": "捕获异常后调用 `span.record_exception(err)` 和 `span.set_status(Status(StatusCode.ERROR, str(err)))`。",
                    },
                ],
                "limits": "Span 属性值只能是基本标量类型（`str`、`int`、`float`、`bool`）或同类型基本元素的列表，不能直接塞嵌套字典或自定义对象（复杂对象需先转成 JSON 字符串）。",
            },
            "counter-metric-console": {
                "title": "用 Counter 计数器累计请求量，按业务标签分组导出到控制台",
                "goal": "除了单条链路追踪，线上大盘还需要知道“每分钟一共处理了多少请求、其中成功和失败各占多少”。用 OpenTelemetry 的 `meter.create_counter(...)` 创建单调递增计数器，每次调用 `counter.add(1, {'route': ...})` 就能实时累加。",
                "result_summary": "创建 `gallery.requests` 计数器并累加数值，经 `PeriodicExportingMetricReader` 刷出到控制台，验证统计点正常导出。",
                "explain": [
                    {
                        "target": "Counter（计数器）只增不减，专算总量与 QPS",
                        "text": "适合记录总请求数、总报错数、累计消耗 Token 数等只增不减的指标；监控后端（如 Prometheus）会自动对 Counter 求差值算出每秒速率（QPS）。",
                    },
                    {
                        "target": "counter.add(1, attributes={'status': 'ok'}) 按维度切片",
                        "text": "附带的字典标签能让你在看板里按接口名、状态码或模型名拆开画折线，不用为每个接口单独建一堆 Counter。",
                    },
                    {
                        "target": "PeriodicExportingMetricReader 周期刷盘",
                        "text": "指标数据不会每次 `add()` 都发网络包，而是由 Reader 在内存里聚合好，按固定周期（或退出前 `force_flush()`）批量导出。",
                    },
                ],
                "modify": [
                    {
                        "change": "记录可升可降的瞬时值（比如当前在线人数或队列长度）",
                        "how": "把 `create_counter` 换成 `meter.create_up_down_counter('queue.size')`，支持传正数增加或传负数减少。",
                    },
                    {
                        "change": "统计大模型累计消耗的输入/输出 Token 数",
                        "how": "建 `tok_counter = meter.create_counter('llm.tokens', unit='token')`，每次调用后 `tok_counter.add(n, {'type': 'input', 'model': 'gpt-4o'})`。",
                    },
                ],
                "limits": "本地演示时 `export_interval_millis` 设得很短以便立刻看到结果，生产环境如果设得过短会疯狂刷屏并增加网络开销（通常设为 15～60 秒）；另外切忌把高基数 ID（如 `user_id`、`request_id`）放进 Metric 标签，否则会撑爆时序数据库。",
            },
            "histogram-latency-metric": {
                "title": "用 Histogram 直方图记录接口延迟，算清 P50 / P95 / P99 耗时",
                "goal": "看接口性能时，“平均耗时 50ms”非常具有欺骗性——可能 99% 的人只花 10ms，但 1% 的倒霉用户等了 4 秒！用 `meter.create_histogram('gallery.latency_ms', unit='ms')` 记录每次耗时，监控系统就能按桶分布算出真实的 P95、P99 长尾延迟。",
                "result_summary": "向 `gallery.latency_ms` 直方图依次写入 `12.0`、`30.0`、`18.0` 三次延迟样本，控制台导出包含计数、总和与分桶统计的直方图数据点。",
                "explain": [
                    {
                        "target": "hist.record(ms, attributes=...) 记录单次观测值",
                        "text": "每次请求结束时把本次耗时毫秒数喂给 `record()`，OpenTelemetry 会自动把它落到对应的耗时桶（Bucket）里并累加 `count`、`sum`、`min`、`max`。",
                    },
                    {
                        "target": "为什么长尾延迟必须用 Histogram 而不是自己算均值？",
                        "text": "平均值在多台服务器汇总时没法还原 P99，而直方图把分布压缩成几个固定桶的计数，跨几十台机器也能精准合并算出全局 P95/P99。",
                    },
                    {
                        "target": "显式标注 unit='ms' 避免单位误解",
                        "text": "写清单位是毫秒（`ms`）还是秒（`s`），防止看板把 30 毫秒误看成 30 秒触发乌龙告警。",
                    },
                ],
                "modify": [
                    {
                        "change": "用 `time.perf_counter()` 精准测量一段代码的执行毫秒数并写入直方图",
                        "how": "写 `t0 = time.perf_counter(); do_work(); hist.record((time.perf_counter() - t0) * 1000, {'op': 'search'})`。",
                    },
                    {
                        "change": "针对大模型秒级延迟自定义更合理的分桶边界（Views）",
                        "how": "默认的毫秒桶偏小，可在 `MeterProvider(views=[View(instrument_name='llm.latency_ms', aggregation=ExplicitBucketHistogramAggregation([100, 500, 1000, 3000, 10000]))])` 里定制桶边界。",
                    },
                ],
                "limits": "本案例使用 SDK 默认的直方图桶边界做演示；真实业务（例如 10 秒级的大模型生成延迟 vs 2 毫秒的缓存读取）建议根据实际延迟量级自定义桶边界，否则所有样本都挤在同一个桶里算不准 P99。",
            },
            "http-client-manual-span": {
                "title": "不装自动探针，手工给一次真实 HTTP GET 请求包上 CLIENT Span",
                "goal": "很多时候你不想引入一整套重型自动埋点插桩包，或者只用标准库 `urllib` 发几个请求。本案例在本机起一个临时 HTTP 服务，演示如何用 `SpanKind.CLIENT` 手工包住一次 HTTP GET，记录状态码并在出错时标记 `StatusCode.ERROR`。",
                "result_summary": "向本机临时 HTTPServer 发起 GET 请求，成功在 `SpanKind.CLIENT` Span 内读回 `body='ok'` 并写入 `http.status_code=200` 属性。",
                "explain": [
                    {
                        "target": "kind=SpanKind.CLIENT 声明这是“向外发起调用”",
                        "text": "OpenTelemetry 靠 `SpanKind` 区分调用方向：对外发请求标 `CLIENT`，接收入口请求标 `SERVER`，这样监控拓扑图就能自动画出“服务 A → 服务 B”的箭头。",
                    },
                    {
                        "target": "Status(StatusCode.OK / ERROR) 标记调用成败",
                        "text": "拿到 200 时标记正常，遇到 5xx 或连接超时时设成 `StatusCode.ERROR`，看板的错误率统计会自动把它算进去。",
                    },
                    {
                        "target": "零额外插件，任何网络库通用",
                        "text": "不管底层用的是 `urllib`、`httpx`、`requests` 还是冷门私有 SDK，套上这套 5 行 `with` 模板都能立刻接入全链路追踪。",
                    },
                ],
                "modify": [
                    {
                        "change": "把当前 Trace 上下文塞进 HTTP 请求头，实现跨微服务分布式追踪",
                        "how": "引入 `from opentelemetry.propagate import inject`，发请求前准备 `headers = {}` 并调用 `inject(headers)`，它会自动写入标准的 `traceparent` 请求头。",
                    },
                    {
                        "change": "如果用的是 `httpx` 或 `requests` 想一键全自动埋点",
                        "how": "安装对应探针包（如 `opentelemetry-instrumentation-httpx`）并调用 `HTTPXClientInstrumentor().instrument()`。",
                    },
                ],
                "limits": "本案例采用手工埋点方式，未安装 `opentelemetry-instrumentation-*` 自动插桩包，因此仅对显式包了 `with` 块的那次请求生效。",
            },
            "llm-ish-completion-span": {
                "title": "按 OpenTelemetry GenAI 规范，给大模型补全调用打上标准 gen_ai.* 属性",
                "goal": "现在越来越多监控平台（Grafana、Datadog、Langfuse、Arize）都开始原生支持 OpenTelemetry 的 `gen_ai.*` 语义约定。本案例用本地假补全函数演示如何按标准写 `gen_ai.request.model`、输入/输出 Token 数和耗时属性，一套埋点通吃所有支持 OTel 的 AI 观测看板。",
                "result_summary": "外包 `llm.completion` Span 调用本地模拟补全函数，记录模型名、Token 统计与耗时等 `gen_ai.*` 标准属性并断言输出非空。",
                "explain": [
                    {
                        "target": "使用标准 gen_ai.* 属性命名",
                        "text": "把模型名、提示词 Token 数、补全 Token 数按 OpenTelemetry GenAI 规范写入属性，未来无论换哪家监控厂商都不用重写埋点代码。",
                    },
                    {
                        "target": "用本地 fake_complete 零成本验证埋点结构",
                        "text": "模拟 50ms 推理延迟并回显提示词片段，在没有外网和 API Key 的环境下也能验证 Span 结构和耗时统计是否准确。",
                    },
                    {
                        "target": "把 LLM 调用无缝融入现有微服务追踪体系",
                        "text": "如果你的后端本来就用 OpenTelemetry 监控数据库和网关，用同一套 OTel 记录大模型调用就能把“前端 → 网关 → RAG 检索 → 大模型 → 写库”拼成一整条不间断的瀑布图。",
                    },
                ],
                "modify": [
                    {
                        "change": "接入真实 OpenAI 响应的 `response.usage` 填写真实 Token 消耗",
                        "how": "调完模型后写入 `span.set_attribute('gen_ai.usage.input_tokens', resp.usage.prompt_tokens)` 和 `gen_ai.usage.output_tokens`。",
                    },
                    {
                        "change": "注意隐私脱敏：决定是否记录完整 Prompt 与回复内容",
                        "how": "含用户敏感信息（PII）的线上环境建议只记录长度/Token/哈希，或通过开关控制仅在脱敏后写入 `gen_ai.prompt` 事件。",
                    },
                ],
                "limits": "本案例未调用真实大模型，仅演示符合 GenAI 风格的 Span 形状与属性写法；OpenTelemetry 的 `gen_ai.*` 语义规范仍在演进中，接入特定观测平台时请核对其支持的属性名版本。",
            },
            "baggage-attach-context": {
                "title": "用 Baggage 在整条调用链上下文里透传租户 ID（tenant=acme）",
                "goal": "在多层函数调用里，最烦的就是为了打个日志或埋个点，被迫把 `tenant_id` 从入口一路传 6 层参数到底层函数！用 OpenTelemetry 的 `baggage.set_baggage('tenant', 'acme')` 挂到当前上下文里，沿途任何深层函数随时 `baggage.get_baggage('tenant')` 就能直接取出来。",
                "result_summary": "将 `tenant='acme'` 写入 Baggage 并绑定到当前上下文，在子 Span 内部成功读回 `tenant='acme'` 并优雅恢复上下文。",
                "explain": [
                    {
                        "target": "baggage.set_baggage(...) + context.attach(ctx)",
                        "text": "`set_baggage` 返回一个带新行李的不可变上下文对象，必须再调 `context.attach(ctx)` 把它激活为当前上下文，下游代码才能读到。",
                    },
                    {
                        "target": "记得用 try ... finally: context.detach(token) 卸掉行李",
                        "text": "请求结束后一定要用 `attach` 返回的 `token` 执行 `context.detach(token)` 还原现场，防止线程/协程复用时把 A 租户的信息串到 B 租户身上！",
                    },
                    {
                        "target": "Baggage 不会自动变成 Span 属性（重要！）",
                        "text": "为了避免泄露敏感数据或撑爆监控存储，Baggage 只负责“透传数据”，如果你想在监控看板里按 `tenant` 搜 Span，需要显式 `span.set_attribute('tenant', baggage.get_baggage('tenant'))`。",
                    },
                ],
                "modify": [
                    {
                        "change": "写一个轻量 `SpanProcessor` 自动把指定白名单 Baggage 拷贝到每个 Span 属性上",
                        "how": "继承 `SpanProcessor`，在 `on_start(span, parent_context)` 里读取 `baggage.get_baggage('tenant', parent_context)` 并自动 `span.set_attribute('tenant', val)`。",
                    },
                    {
                        "change": "跨 HTTP 微服务透传 Baggage",
                        "how": "借助 `opentelemetry.propagate.inject(headers)`，Baggage 会自动通过标准 `baggage: tenant=acme` HTTP 头传给下游服务。",
                    },
                ],
                "limits": "Baggage 里的键值对不会自动出现在 Span 属性里，需要手动拷贝或配合自定义 Processor；另外切勿往 Baggage 里塞密码、Token 等敏感凭据，因为它可能随 HTTP 请求头透传到外部服务。",
            },
        },
    },
    "eval-observability/ragas": {
        "taxonomy": [
            {
                "id": "data",
                "name": "组装 RAG 评测样本与数据集",
                "description": "把单轮问答（提问、模型回答、参考答案、检索上下文）装进 `SingleTurnSample`，再打包成 `EvaluationDataset` 供批量评测。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["sample", "构造单轮样本"],
                    ["dataset", "打包评测数据集"],
                ],
            },
            {
                "id": "nonllm",
                "name": "零 API 费的本地非 LLM 打分指标",
                "description": "不花一分钱模型费、断网也能毫秒级跑完：字符相似度、精确匹配和关键信息子串存在性检查。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["sim", "字符串相似度"],
                    ["exact", "完全精确匹配"],
                    ["presence", "关键答案子串检测"],
                ],
            },
            {
                "id": "batch",
                "name": "批量对比多条样本得分",
                "description": "循环给多组问答打分并做高低对比，快速搭建离线回归基线。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["loop", "批量打分与对比"],
                ],
            },
            {
                "id": "llm-metrics",
                "name": "大模型裁判指标（Faithfulness 等，需密钥）",
                "description": "了解 RAGAS 招牌的忠实度（Faithfulness）等 LLM 指标的环境要求，以及无密钥时的诚实跳过做法。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["faith", "忠实度指标与密钥要求"],
                ],
            },
            {
                "id": "common",
                "name": "环境导入与版本自检",
                "description": "确认 `ragas` 版本与新版数据结构（v0.4+）可正常加载。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["import", "版本与核心类探活"],
                ],
            },
        ],
        "cases": {
            "import-probe": {
                "title": "环境自检：确认 ragas 版本与 SingleTurnSample 可正常导入",
                "goal": "RAGAS 从 0.1/0.2 演进到 0.3/0.4 经历了较大的模块路径调整（如引入 `SingleTurnSample` 和 `metrics.collections`）。写评测脚本前先跑一遍导入探针，确认当前装的是哪个版本、核心类能顺利加载。",
                "result_summary": "成功导入 `ragas` 与 `SingleTurnSample`，打印当前版本号并验证核心数据结构就绪。",
                "explain": [
                    {
                        "target": "ragas.dataset_schema.SingleTurnSample",
                        "text": "这是新版 RAGAS 用来表达“一轮 RAG 问答”的标准 Pydantic 数据模型，替代了早期松散的字典格式。",
                    },
                    {
                        "target": "打印 __version__ 确认 API 世代",
                        "text": "网上的旧教程代码经常因为版本跨代（0.2 vs 0.4）而 `ImportError`；先看清版本号就能立刻对应查对口的文档。",
                    },
                    {
                        "target": "完全离线零密钥即可完成环境体检",
                        "text": "不触发任何模型下载或网络请求，适合放进环境初始化检查脚本。",
                    },
                ],
                "modify": [
                    {
                        "change": "顺便探测本地非 LLM 指标集合是否可用",
                        "how": "追加 `from ragas.metrics.collections import ExactMatch, StringPresence, NonLLMStringSimilarity` 一起校验。",
                    },
                    {
                        "change": "检查是否装了 `rapidfuzz`（字符串相似度指标的底层依赖）",
                        "how": "加一句 `import rapidfuzz; print(rapidfuzz.__version__)` 提前排除缺包问题。",
                    },
                ],
                "limits": "RAGAS 在 0.3 → 0.4 之间存在破坏性 API 变更（例如 `metrics.collections` 路径和字段名调整），复制旧版网文代码时请务必对照本机实际版本号。",
            },
            "single-turn-sample-build": {
                "title": "构造 SingleTurnSample：把提问、回答、参考答案和召回文档整齐打包",
                "goal": "做 RAG（检索增强生成）评测，光看问题和答案不够，还得把“当时向量库召回了哪几段参考资料”一并带上。用 `SingleTurnSample` 把 `user_input`、`response`、`reference` 和 `retrieved_contexts` 规范地装在一起。",
                "result_summary": "成功构造包含提问「埃菲尔铁塔在哪？」、回答、参考答案与召回上下文的 `SingleTurnSample`，验证所有字段完整可读。",
                "explain": [
                    {
                        "target": "user_input 与 response（一问一答核心）",
                        "text": "分别对应用户发来的问题和你的 RAG 系统最终生成的回复文本。",
                    },
                    {
                        "target": "retrieved_contexts（检索召回的文档片段列表）",
                        "text": "必须是 `list[str]`；后续评判“回答有没有胡编乱造（Faithfulness）”和“检索找得准不准（Context Precision）”全靠它。",
                    },
                    {
                        "target": "reference（人工标准参考答案，单字符串）",
                        "text": "在新版 RAGAS（v0.4）中，`reference` 统一为单个字符串（不再像极早期那样叫 `ground_truths` 列表），用来做答案正确性和相似度比对。",
                    },
                ],
                "modify": [
                    {
                        "change": "导出成字典存成 JSONL 评测集文件方便团队协同维护",
                        "how": "调用 `s.model_dump()`（或 `s.to_dict()`）直接序列化为标准 JSON 字典。",
                    },
                    {
                        "change": "如果要评测多轮聊天对话而不是单轮问答",
                        "how": "改用同模块下的 `MultiTurnSample`，把多轮 `HumanMessage`/`AIMessage` 列表传给 `user_input`。",
                    },
                ],
                "limits": "在 v0.4 中 `reference` 是单字符串类型，不能再传列表；如果某些指标只需要部分字段，未填字段默认为 `None`，但若漏填了目标指标必需的字段会在打分阶段报错。",
            },
            "evaluation-dataset-from-list": {
                "title": "用 EvaluationDataset 把多条问答样本打包成标准评测集",
                "goal": "真实项目里动辄几十上百条评测问答，一条条手传太散乱。把 `SingleTurnSample` 列表塞进 `EvaluationDataset(samples=rows)`，它既能像列表一样遍历和取长度，还能一键转成 Pandas DataFrame 或 HuggingFace Dataset。",
                "result_summary": "用 2 条 `SingleTurnSample` 成功构造 `EvaluationDataset`，验证数据集长度 `len == 2` 且样本完整。",
                "explain": [
                    {
                        "target": "EvaluationDataset(samples=rows) 统一容器",
                        "text": "直接接收 `SingleTurnSample` 列表，自动校验每条样本的字段结构一致性，避免跑到第 80 条才发现某条数据缺字段。",
                    },
                    {
                        "target": "天然打通 Pandas 与 HuggingFace datasets",
                        "text": "内置 `ds.to_pandas()`、`ds.to_hf_dataset()` 和 `EvaluationDataset.from_list(dict_list)`，导入导出 CSV/JSONL/Parquet 非常顺滑。",
                    },
                    {
                        "target": "作为 ragas.evaluate() 的标准输入",
                        "text": "组装好 `EvaluationDataset` 后，后续想换 10 套不同的打分指标复跑，只需复用这同一份数据集对象。",
                    },
                ],
                "modify": [
                    {
                        "change": "直接从纯字典列表（比如刚从 JSON 文件读出来的）构造数据集",
                        "how": "调用 `ds = EvaluationDataset.from_list([{'user_input': '...', 'response': '...', 'reference': '...'}])`，省去手写 `SingleTurnSample`。",
                    },
                    {
                        "change": "导出成表格发给产品经理一起审阅",
                        "how": "调用 `ds.to_pandas().to_csv('eval_samples.csv', index=False)`。",
                    },
                ],
                "limits": "所有样本打包进 `EvaluationDataset` 时会驻留在内存里；如果评测集高达数十万条，建议分批切分成多个小 Dataset 跑，防止内存占用过高。",
            },
            "nonllm-string-similarity": {
                "title": "零 API 费打分：用 NonLLMStringSimilarity 算模型回答与参考答案的编辑相似度",
                "goal": "想快速验证改完 Prompt 后答案有没有偏离参考答案，但不想每次本地调试都花钱调大模型？用 RAGAS 内置的 `NonLLMStringSimilarity`（底层基于 Levenshtein 编辑距离），离线、零成本、毫秒级给出 0～1 的相似度分数。",
                "result_summary": "使用 `NonLLMStringSimilarity` 对相似中文句打分，输出落在 `[0, 1]` 区间内且偏高的连续相似度分数。",
                "explain": [
                    {
                        "target": "NonLLMStringSimilarity + DistanceMeasure.LEVENSHTEIN",
                        "text": "属于 `ragas.metrics.collections` 的新一代同步指标，直接调 `scorer.score(response=..., reference=...).value` 就能拿到 0～1 分数，无需配置任何 LLM 客户端。",
                    },
                    {
                        "target": "为什么在评测流水线里保留非 LLM 指标？",
                        "text": "它 100% 确定、不随模型波动、不花钱，非常适合作为快速冒烟基线，先把明显答偏或空回复筛掉，再把通过的样本交给昂贵的大模型裁判精评。",
                    },
                    {
                        "target": "底层由 RapidFuzz C++ 引擎驱动",
                        "text": "计算速度极快，几千条问答样本一秒内就能全部算完。",
                    },
                ],
                "modify": [
                    {
                        "change": "切换不同的距离算法（如 Hamming 或 Jaro-Winkler）",
                        "how": "把 `distance_measure=DistanceMeasure.LEVENSHTEIN` 替换成 `DistanceMeasure.JARO_WINKLER`（对开头相同的短词更友好）。",
                    },
                    {
                        "change": "先做标点和空白清洗再打分，减少纯排版差异扣分",
                        "how": "打分前把 `response` 和 `reference` 都用 `.strip()` 去掉多余换行和句末标点。",
                    },
                ],
                "limits": "需要环境中安装 `rapidfuzz`；且字符相似度不懂同义改写（例如「巴黎是法国首都」和「法国的首都位于巴黎」字序变了分数就会明显下降），语义等价评估仍需 LLM 指标。",
            },
            "exact-match-score": {
                "title": "用 ExactMatch 做“一字不差”精确匹配：专治分类标签、实体名与选择题评测",
                "goal": "如果任务是抽取股票代码、判断工单分类（`billing`/`technical`）或者回答“中国首都是哪座城市”这种标准短答，回答对就是 `1.0`、差一个字就是 `0.0`。用 `ExactMatch` 一行就能给出干脆利落的 0/1 准确率。",
                "result_summary": "`'北京'` 匹配 `'北京'` 得 `1.0`，不相等样本得 `0.0`，验证二值打分准确无误。",
                "explain": [
                    {
                        "target": "ExactMatch().score(response=..., reference=...)",
                        "text": "完全相等返回 `1.0`，只要多一个空格、标点或大小写不同就返回 `0.0`，是最严苛的零误差准星。",
                    },
                    {
                        "target": "非常适合结构化抽取与封闭式分类评测",
                        "text": "当你用 Instructor 或 JSON Schema 抽出了确定字段（币种、邮编、状态码）时，用 `ExactMatch` 算整集准确率最直接可信。",
                    },
                    {
                        "target": "零依赖、零延迟",
                        "text": "纯本地比对，完全不需要 LLM 或额外重型包。",
                    },
                ],
                "modify": [
                    {
                        "change": "忽略前后空格与英文字母大小写差异",
                        "how": "传入前做一次轻度归一化：`scorer.score(response=resp.strip().lower(), reference=ref.strip().lower())`。",
                    },
                    {
                        "change": "算出整套测试集的精确匹配准确率（EM Accuracy）",
                        "how": "对所有样本求 `sum(float(scorer.score(response=r, reference=ref).value) for r, ref in pairs) / len(pairs)`。",
                    },
                ],
                "limits": "对开放式生成回答过于严苛（比如标准答案是 `'北京'`，模型答 `'中国的首都是北京。'` 会直接得 `0.0`）；这类场景请改用 `StringPresence` 或大模型语义指标。",
            },
            "string-presence-score": {
                "title": "用 StringPresence 检查模型长回答里有没有包含关键标准答案",
                "goal": "大模型往往很客气，标准答案只是 `'巴黎'`，它偏要答 `'根据资料，法国的首都是巴黎。'`——用 `ExactMatch` 会冤枉它得 0 分！用 `StringPresence` 只要确认参考关键词确实出现在回答里就给 `1.0`。",
                "result_summary": "包含参考关键词的回答命中得 `1.0`，未包含的回答得 `0.0`，验证子串检测生效。",
                "explain": [
                    {
                        "target": "StringPresence().score(response=..., reference=...)",
                        "text": "检查 `reference` 是否作为子串出现在 `response` 之中：出现记 `1.0`，没出现记 `0.0`，比精确匹配更契合大模型自然语言回复的习惯。",
                    },
                    {
                        "target": "适合事实型短答的快速离线筛选",
                        "text": "比如查数字（`'2397.50'`）、查人名、查型号、查政策条文编号，只要核心事实词命中就算过关。",
                    },
                    {
                        "target": "注意防范“否定句误命中”",
                        "text": "如果模型回答「不是巴黎」，单纯子串匹配依然会命中 `'巴黎'`，因此它适合作为初筛，高风险场景需搭配语义裁判。",
                    },
                ],
                "modify": [
                    {
                        "change": "检查回答是否同时包含多个必须提及的要点",
                        "how": "对要点列表循环调 `StringPresence`，计算命中要点的比例作为覆盖率得分。",
                    },
                    {
                        "change": "统一转小写以消除英文大小写敏感问题",
                        "how": "打分前传入 `response=resp.lower(), reference=ref.lower()`。",
                    },
                ],
                "limits": "大小写是否敏感取决于具体实现版本；且它只看字面包含关系，无法识别否定句（“不是 X”）或同义词表达，复杂问答仍需结合 LLM 裁判。",
            },
            "batch-nonllm-scores": {
                "title": "批量给多组问答跑非 LLM 评分，横向比较相似句与无关句的区分度",
                "goal": "单个分数孤零零看不出好坏，真正写评测时总要把一批正例和反例放在一起批量跑分，确认指标确实能把“靠谱回答”和“乱答”拉开明显差距。",
                "result_summary": "对两对中文样本批量运行 `NonLLMStringSimilarity`，断言相近句（巴黎首都）的分数明显高于无关句（`'xyz'`）。",
                "explain": [
                    {
                        "target": "复用同一个 scorer 实例批量循环打分",
                        "text": "只需初始化一次 `NonLLMStringSimilarity()`，就可以在循环里高速给成百上千条样本打分，零重复初始化开销。",
                    },
                    {
                        "target": "用正反例对照检验指标区分度",
                        "text": "「巴黎是法国首都」vs「巴黎是法国的首都」拿到高分，「完全不同的句子」vs「xyz」拿到极低分，证明打分管线和排序方向完全正确。",
                    },
                    {
                        "target": "轻松接入 CI 回归对比",
                        "text": "把每次改 Prompt 后的整批平均分存下来，新版本平均分若大幅下跌就能在上线前及时叫停。",
                    },
                ],
                "modify": [
                    {
                        "change": "把每条样本的打分结果汇总成 Pandas 表格并按低分排序抓 Bad Case",
                        "how": "把 `(resp, ref, score)` 收集进 `pd.DataFrame` 后执行 `df.sort_values('score').head(10)`，最差的 10 条立现眼前。",
                    },
                    {
                        "change": "同时跑 `ExactMatch`、`StringPresence` 和 `NonLLMStringSimilarity` 三个指标",
                        "how": "在一个字典里放三个 scorer，循环每条样本同时记下三列分数，一表看清字面精确度与包含度。",
                    },
                ],
                "limits": "非 LLM 指标批量跑分虽然极快且免费，但仅反映字面接近度；要评估 RAG 是否存在幻觉或上下文召回遗漏，仍需配置密钥启用 LLM 指标。",
            },
            "faithfulness-requires-llm": {
                "title": "RAG 招牌指标 Faithfulness（忠实度）的密钥门控与诚实跳过示范",
                "goal": "RAG 系统最怕大模型“放飞自我”——明明参考文档没写，它却靠记忆瞎编了一堆听起来很像真的话。RAGAS 的 `Faithfulness` 专门用大模型逐句核对回答有没有脱离 `retrieved_contexts`；本案例演示如何检查密钥，没配密钥时诚实跳过而不是伪造假分。",
                "result_summary": "检测到未设置 `OPENAI_API_KEY` / `RAGAS_LLM_API_KEY` 时，清晰打印 `EXTERNAL` 环境要求说明并正常退出；配好密钥后可直接实跑。",
                "explain": [
                    {
                        "target": "Faithfulness（忠实度）到底怎么算？",
                        "text": "裁判大模型会先把 `response` 拆成若干独立陈述句，再逐句比对 `retrieved_contexts` 看能不能推出这句话，最后算出“有据可查的句子数 ÷ 总句子数”。",
                    },
                    {
                        "target": "先检查 OPENAI_API_KEY / RAGAS_LLM_API_KEY 再启动",
                        "text": "避免在离线或无密钥环境里直接撞进一堆冗长的网络超时堆栈，而是用一句人话直接告诉开发者需要配置哪个环境变量。",
                    },
                    {
                        "target": "诚实标注 external，绝不编造虚假高分",
                        "text": "评测系统的生命线是诚实：没调到裁判模型就明确标 `EXTERNAL/SKIP`，绝不用随机数凑一个 `0.95` 糊弄报表。",
                    },
                ],
                "modify": [
                    {
                        "change": "配置密钥后把裁判模型换成便宜快速的 `gpt-4o-mini` 或 DeepSeek",
                        "how": "使用 `ragas.llms.llm_factory('gpt-4o-mini', client=OpenAI(...))` 注入自定义 OpenAI 兼容客户端，大幅降低评测账单。",
                    },
                    {
                        "change": "搭配 `ContextPrecision` 和 `AnswerRelevancy` 组成完整 RAG 体检三件套",
                        "how": "在 `ragas.evaluate(dataset, metrics=[Faithfulness(), ResponseRelevancy(), LLMContextPrecisionWithoutReference()])` 里一次跑全。",
                    },
                ],
                "limits": "本仓库本地验证默认不带云端密钥，因此无密钥时会诚实走 `EXTERNAL` 说明分支；真正运行 `Faithfulness` 需要有效 LLM API 密钥与外网访问，且单条样本会触发多次内部裁判调用。",
            },
        },
    },
    "ai-ml-engineering/diffusers": {
        "taxonomy": [
            {
                "id": "env",
                "name": "环境与 GPU 硬件自检",
                "description": "先确认 `diffusers`、`torch` 版本以及本机有没有可用 CUDA GPU，做到心里有数。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["probe", "版本与 GPU 探测"],
                ],
            },
            {
                "id": "api",
                "name": "拆解文生图的核心四大零件",
                "description": "不用下载几个 GB 的模型权重，在本地纯 CPU 下就能亲手实例化并看懂扩散模型的四大核心组件：`Pipeline`、`Scheduler`、`VAE` 和 `UNet`。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["pipe", "一键流水线（Pipeline）"],
                    ["sched", "去噪调度器（Scheduler）"],
                    ["vae", "图像编解码器（VAE）"],
                    ["unet", "核心去噪网络（UNet）"],
                ],
            },
            {
                "id": "run",
                "name": "加载预训练权重生成图片（需模型/GPU）",
                "description": "展示标准的 `from_pretrained` 推理入口，并在未指定模型或无硬件时诚实跳过、绝不假装生成成功。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["infer", "预训练模型推理入口"],
                ],
            },
        ],
        "cases": {
            "diffusers-import-probe": {
                "title": "环境自检：确认 diffusers 与 PyTorch 版本，以及本机有没有 CUDA 显卡",
                "goal": "跑文生图模型前，最先要确认三件事：`diffusers` 装好了没、`torch` 版本对不对、有没有可用的 GPU 加速。跑一遍轻量探针，几秒钟摸清当前机器的算力家底。",
                "result_summary": "打印 `diffusers` 与 `torch` 版本号以及 `torch.cuda.is_available()` 硬件状态；未安装时优雅打印 `SKIP`。",
                "explain": [
                    {
                        "target": "diffusers.__version__ 与 torch.__version__",
                        "text": "扩散模型生态更新极快（SDXL、Flux、SD3 对新版 `diffusers` 要求高），先核对版本号能提前避开大部分 `ImportError` 和算子不兼容。",
                    },
                    {
                        "target": "torch.cuda.is_available() 检测 NVIDIA 显卡",
                        "text": "返回 `True` 说明可用 CUDA 加速推理；如果是 Apple Silicon Mac，还可以顺手查 `torch.backends.mps.is_available()` 看能不能走 MPS 加速。",
                    },
                    {
                        "target": "捕获缺包异常而不直接炸栈",
                        "text": "在未安装重型深度学习依赖的轻量环境中安全打印 `SKIP`，方便跨环境自动化巡检。",
                    },
                ],
                "modify": [
                    {
                        "change": "同时检测苹果芯片（MPS）和显存大小",
                        "how": "追加 `print('mps=', torch.backends.mps.is_available())`，若 `cuda` 可用再打印 `torch.cuda.get_device_name(0)` 与显存 GB 数。",
                    },
                    {
                        "change": "顺手检测 `accelerate` 和 `safetensors` 是否装齐",
                        "how": "导入 `accelerate` 与 `safetensors`——装齐这两个包后模型加载速度会快很多且显存占用更低。",
                    },
                ],
                "limits": "能成功导入 `diffusers` 和 `torch` 只说明 Python 包在位，不代表本机有足够显存或已下载好模型权重可以直接出图。",
            },
            "diffusion-pipeline-structure": {
                "title": "认识万能总入口 DiffusionPipeline：检查 from_pretrained 加载接口",
                "goal": "Hugging Face 上有上万个不同架构的扩散模型（SD 1.5、SDXL、Flux 等），难道每种都得记不同的类名？`DiffusionPipeline.from_pretrained(model_id)` 会自动读取模型目录里的 `model_index.json`，自动帮你挑出最匹配的具体管线类！",
                "result_summary": "成功导入 `DiffusionPipeline` 并验证 `hasattr(DiffusionPipeline, 'from_pretrained')` 为 `True`，零下载开销。",
                "explain": [
                    {
                        "target": "DiffusionPipeline 是所有生成管线的万能入口",
                        "text": "不管仓库里放的是文生图、图生图还是文生视频，只要调用 `DiffusionPipeline.from_pretrained('模型ID')`，它就会按配置文件自动组装好文本编码器、UNet/DiT、VAE 和调度器。",
                    },
                    {
                        "target": "本案例刻意不触发网络下载",
                        "text": "只验证类与接口存在性，避免一运行就往你硬盘里偷偷下 5 GB 的模型文件。",
                    },
                    {
                        "target": "支持本地目录与 Hugging Face Hub 无缝切换",
                        "text": "`from_pretrained` 既可以传在线模型名，也可以直接传你提前下好的本地文件夹路径（配合 `local_files_only=True` 纯离线加载）。",
                    },
                ],
                "modify": [
                    {
                        "change": "真正加载模型时用半精度（fp16/bf16）直接省一半显存",
                        "how": "写成 `DiffusionPipeline.from_pretrained(model_id, torch_dtype=torch.float16).to('cuda')`。",
                    },
                    {
                        "change": "显存紧张时开启模型 CPU 卸载（CPU Offload）",
                        "how": "加载完调用 `pipe.enable_model_cpu_offload()`，把暂时不用的子模块挪回内存，8GB 显存也能跑大模型。",
                    },
                ],
                "limits": "本案例仅检查 `DiffusionPipeline` 的 API 结构，不下载权重也不做实际图像推理。",
            },
            "stable-diffusion-pipeline-import": {
                "title": "导入经典文生图管线 StableDiffusionPipeline，认识具体任务管线类",
                "goal": "除了万能的 `DiffusionPipeline`，当你明确知道自己在跑 Stable Diffusion 1.5/2.1 且希望获得 IDE 代码补全和精确类型提示时，可以直接导入专属的 `StableDiffusionPipeline`。",
                "result_summary": "成功导入并打印 `StableDiffusionPipeline` 类对象，确认核心文生图管线可用。",
                "explain": [
                    {
                        "target": "具体管线类 vs 万能 DiffusionPipeline",
                        "text": "直接导入 `StableDiffusionPipeline` 后，编辑器能直接提示 `prompt`、`negative_prompt`、`num_inference_steps`、`guidance_scale` 等专属参数，写代码更不容易拼错。",
                    },
                    {
                        "target": "一根管线串联“文字 → 潜空间去噪 → 像素出图”",
                        "text": "它内部把文本编码器（CLIP）、去噪网络（UNet）、调度器（Scheduler）和图像解码器（VAE）粘合在一起，外部只需传一句提示词就能出图。",
                    },
                    {
                        "target": "同类家族按任务清晰拆分",
                        "text": "图生图用 `StableDiffusionImg2ImgPipeline`，局部重绘用 `StableDiffusionInpaintPipeline`，SDXL 用 `StableDiffusionXLPipeline`。",
                    },
                ],
                "modify": [
                    {
                        "change": "改用更新一代的 SDXL 或 Flux 管线类",
                        "how": "分别导入 `from diffusers import StableDiffusionXLPipeline` 或 `from diffusers import FluxPipeline`。",
                    },
                    {
                        "change": "给管线无缝切换更快的采样调度器",
                        "how": "加载完 `pipe` 后一行替换：`pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)`，通常 20 步就能出高质量图。",
                    },
                ],
                "limits": "本案例只验证类可正常导入，不调用 `from_pretrained` 加载预训练权重。",
            },
            "ddim-scheduler-config": {
                "title": "实例化 DDIMScheduler：看懂决定“几步去噪出图”的调度器配置",
                "goal": "文生图时常听人说“换个 DDIM / DPM++ 采样器，20 步就能出清晰图，不用跑 1000 步”——背后干活的就是 `Scheduler`（调度器）。本案例零权重实例化一个 `DDIMScheduler`，把它的核心配置字段直接打印出来看明白。",
                "result_summary": "构造默认 `DDIMScheduler`，打印前 8 个配置键名与 `num_train_timesteps`（默认 1000），验证配置对象完整可读。",
                "explain": [
                    {
                        "target": "Scheduler（调度器）在扩散模型里负责什么？",
                        "text": "UNet 每次只负责预测当前画面里有多少噪点，而 `Scheduler` 决定“按什么数学步长把这些噪点一步步减掉”，直接决定出图速度和画面风格。",
                    },
                    {
                        "target": "sch.config.num_train_timesteps（通常为 1000）",
                        "text": "表示模型训练时把“清晰图 → 纯雪花噪点”划分成了 1000 个时间步；推理时 DDIM 可以跨大步跳着走（比如只走 20～50 步）。",
                    },
                    {
                        "target": "sch.config 是可序列化字典（FrozenDict）",
                        "text": "通过 `from_config(old_scheduler.config)` 可以把这套噪声表参数无损迁移给别的调度器，实现一键换采样器。",
                    },
                ],
                "modify": [
                    {
                        "change": "模拟设置推理步数为 20 步，看看跳步时间序列长什么样",
                        "how": "调用 `sch.set_timesteps(20)` 再打印 `sch.timesteps`，就能看到它从 950 一路跳到 0 的 20 个离散步号。",
                    },
                    {
                        "change": "换成当前最常用的高速调度器 `EulerDiscreteScheduler` 或 `DPMSolverMultistepScheduler`",
                        "how": "导入 `from diffusers import DPMSolverMultistepScheduler`，用 `DPMSolverMultistepScheduler.from_config(sch.config)` 直接切换。",
                    },
                ],
                "limits": "调度器本身不含神经网络权重，纯靠数学公式更新张量，因此本案例只能展示配置与步长机制，不能单独生成图像。",
            },
            "autoencoderkl-structure": {
                "title": "用迷你配置亲手搭一个 AutoencoderKL（VAE），理解“潜空间压缩”原理",
                "goal": "为什么 Stable Diffusion 能在普通消费级显卡上画高清图？秘诀就在于 `AutoencoderKL`（变分自编码器，简称 VAE）：它先把占内存巨大的高清 RGB 图片压缩成极小的“潜空间（Latent）”特征图让 UNet 去画，画完再由 VAE 解码还原成高清像素！",
                "result_summary": "使用极小通道配置（`block_out_channels=[32]`、`latent_channels=4`）在本地纯 CPU 秒级构造出 `AutoencoderKL` 实例。",
                "explain": [
                    {
                        "target": "in_channels=3 / out_channels=3 与 latent_channels=4",
                        "text": "外部输入输出都是普通 3 通道 RGB 彩图，内部压缩后的潜空间则是 4 通道紧凑特征图（典型宽高各缩小 8 倍，像素量直接缩小 64 倍！）。",
                    },
                    {
                        "target": "用极小尺寸配置（32 通道）秒级本地建网",
                        "text": "不用加载几百 MB 的预训练 VAE，用小配置在纯 CPU 上几十毫秒就能把真实网络骨架跑起来，方便学习结构或写单元测试。",
                    },
                    {
                        "target": "encode() 压进潜空间，decode() 还原回清晰图片",
                        "text": "在真实图生图或微调训练中，先调 `vae.encode(img)` 把图片压成 latent，去噪后再 `vae.decode(latent)` 恢复成肉眼可见的图片。",
                    },
                ],
                "modify": [
                    {
                        "change": "喂一张假随机图像张量跑一次真实的前向编解码",
                        "how": "构造 `x = torch.randn(1, 3, 64, 64)`，调用 `out = vae(x).sample`，打印 `out.shape` 验证输出依然是 `(1, 3, 64, 64)`。",
                    },
                    {
                        "change": "在高清大图推理显存不足时开启 VAE 切片解码",
                        "how": "在真实管线上调用 `vae.enable_tiling()` 或 `vae.enable_slicing()`，把大图切块解码避免爆显存。",
                    },
                ],
                "limits": "本案例构造的是随机初始化的迷你结构模型，不含预训练权重，不能把真实图片清晰重建出来，仅用于理解网络架构与 API 用法。",
            },
            "vae-image-processor": {
                "title": "用 VaeImageProcessor 搞懂图片喂进模型前与出图后的标准缩放/归一化流程",
                "goal": "为什么把普通 0～255 的 PIL 图片直接丢给 VAE 会报错，或者解码出来的张量看着发灰发暗？因为模型内部要求像素归一化到 `[-1, 1]` 且尺寸必须是 `vae_scale_factor`（通常为 8）的整数倍。`VaeImageProcessor` 把这套繁琐的预处理与后处理全封装好了。",
                "result_summary": "成功实例化 `VaeImageProcessor(vae_scale_factor=8)` 并打印处理器配置，验证预处理工具可用。",
                "explain": [
                    {
                        "target": "vae_scale_factor=8（为什么出图尺寸总要求是 8 的倍数？）",
                        "text": "标准 SD 的 VAE 有 3 次 2 倍下采样（$2^3 = 8$），所以输入图像的宽高必须是 8 的整数倍，`VaeImageProcessor` 会自动帮你对齐裁剪或缩放。",
                    },
                    {
                        "target": "preprocess() 把 PIL/NumPy 图片转成 [-1, 1] 张量",
                        "text": "自动完成通道重排（HWC → NCHW）、像素从 `[0, 255]` 映射到 `[-1, 1]`，直接喂给 `vae.encode()` 零报错。",
                    },
                    {
                        "target": "postprocess() 把模型输出变回可直接保存的 PIL 图片",
                        "text": "反归一化回 `[0, 255]` 的 `uint8` 并转成 `PIL.Image`，直接调 `.save('out.png')` 就能看图。",
                    },
                ],
                "modify": [
                    {
                        "change": "把一张随机生成的假张量用 `postprocess` 转成 PIL 图片列表",
                        "how": "调用 `imgs = proc.postprocess(torch.randn(1, 3, 64, 64), output_type='pil')`，`imgs[0]` 就是标准 PIL 图像对象。",
                    },
                    {
                        "change": "需要对接 OpenCV/NumPy 流水线时直接输出 NumPy 数组",
                        "how": "把 `output_type='pil'` 改成 `output_type='np'` 即可拿到 `(B, H, W, 3)` 浮点数组。",
                    },
                ],
                "limits": "本案例仅演示独立实例化 `VaeImageProcessor`，未加载完整扩散管线。",
            },
            "unet-config-structure": {
                "title": "用迷你配置搭建核心去噪网络 UNet2DConditionModel（理解文字如何引导画画）",
                "goal": "扩散模型里干最重体力活、参数量最大的核心大脑就是 `UNet2DConditionModel`：它一边看当前带噪点的潜空间画面，一边听文字提示词（Condition）的指挥，一步步猜出该去掉哪些噪点。本案例用极小配置在纯 CPU 上把这座大脑搭出来看看。",
                "result_summary": "使用 `sample_size=32`、`in_channels=4`、`block_out_channels=(32, 64)` 成功构建迷你 `UNet2DConditionModel` 实例。",
                "explain": [
                    {
                        "target": "为什么叫“ConditionModel”（条件去噪网络）？",
                        "text": "它不仅接收 4 通道的带噪潜空间图（`in_channels=4`）和当前步号 `timestep`，还接收文本编码器算出来的文字向量（`encoder_hidden_states`），通过交叉注意力让画面听懂你的文字提示。",
                    },
                    {
                        "target": "编码器下采样 + 解码器上采样的 U 形结构",
                        "text": "`down_block_types` 先把特征图越压越小抓取全局构图，再经上采样块恢复分辨率画清细节，同时用跳跃连接保留空间位置。",
                    },
                    {
                        "target": "迷你配置适合本地开发 LoRA / ControlNet 单元测试",
                        "text": "用 `(32, 64)` 通道建一个几百 KB 的微型 UNet，在普通笔记本上就能几毫秒测试自定义前向传播或 LoRA 注入逻辑。",
                    },
                ],
                "modify": [
                    {
                        "change": "查看这个迷你 UNet 一共有多少可训练参数",
                        "how": "打印 `sum(p.numel() for p in unet.parameters())`，对比真实 SD 1.5 UNet 的约 8.6 亿参数感受体量差距。",
                    },
                    {
                        "change": "跑一次带随机潜空间与时间步的假前向传播",
                        "how": "传入 `unet(torch.randn(1, 4, 32, 32), timestep=10, encoder_hidden_states=torch.randn(1, 77, unet.config.cross_attention_dim)).sample`。",
                    },
                ],
                "limits": "这是随机初始化权重的微型结构示例，不包含预训练参数，无法生成有意义的真实图像。",
            },
            "from-pretrained-or-skip": {
                "title": "标准预训练文生图推理入口：未配模型时诚实 SKIP，绝不假装出图",
                "goal": "写面向多环境的文生图脚本时，既要给出完整的 `from_pretrained` 推理模板，又要避免在没有 GPU 或没下模型的机器上卡死下载几个 GB。通过读取环境变量 `DIFFUSERS_MODEL`，没设就诚实打印 `SKIP_EXTERNAL` 退出，设了本地或在线模型 ID 再真正加载推理。",
                "result_summary": "未设置 `DIFFUSERS_MODEL` 时明确打印 `SKIP_EXTERNAL` 提示并安全退出；配置有效模型路径后可执行真实管线加载与推理。",
                "explain": [
                    {
                        "target": "DIFFUSERS_MODEL 环境变量门控",
                        "text": "把动辄数 GB 的模型路径外部化：默认跑脚本零下载、秒退出；真正有显卡和模型时 `export DIFFUSERS_MODEL=你的模型路径` 即可开跑。",
                    },
                    {
                        "target": "诚实跳过，绝不伪造成功出图",
                        "text": "明确输出 `SKIP_EXTERNAL` 告知当前环境缺模型配置，既不会在 CI 机器里撑爆磁盘，也不会误导你以为已经生成了图片。",
                    },
                    {
                        "target": "无缝兼容 Hugging Face Hub ID 与本地离线文件夹",
                        "text": "无论 `DIFFUSERS_MODEL` 填在线仓库名还是本地下好的目录，底层 `DiffusionPipeline.from_pretrained(model)` 都能直接识别。",
                    },
                ],
                "modify": [
                    {
                        "change": "在本地已有小模型测试权重时，指定参数跑完并保存 PNG",
                        "how": "设置 `export DIFFUSERS_MODEL=/path/to/sd-model` 后，调用 `img = pipe('a cute cat', num_inference_steps=20).images[0]; img.save('cat.png')`。",
                    },
                    {
                        "change": "固定随机种子（Generator）让同一句提示词每次画出完全一样的图",
                        "how": "传入 `generator=torch.Generator(device).manual_seed(42)`，方便对比不同参数对画面的影响。",
                    },
                ],
                "limits": "在无 GPU 或未配置 `DIFFUSERS_MODEL` 的普通机器上本案例会走 `SKIP_EXTERNAL` 分支；真实运行现代扩散模型通常需要 6～16 GB 以上显存及数 GB 磁盘空间。",
            },
        },
    },
    "ai-ml-engineering/librosa": {
        "taxonomy": [
            {
                "id": "env",
                "name": "环境与音频库自检",
                "description": "确认 `librosa` 版本可用，检查音频处理底座是否就绪。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["probe", "版本探活"],
                ],
            },
            {
                "id": "io",
                "name": "读写音频文件（WAV）",
                "description": "用代码生成一段合成 WAV 测试音频，再用 `librosa.load` 读回成浮点波形数组和采样率。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["load", "加载 WAV 波形"],
                ],
            },
            {
                "id": "feat",
                "name": "提取声音特征（频谱、MFCC、音量、节拍）",
                "description": "把看不见的一维声音波形变成 AI 和音乐分析看得懂的四大核心特征：STFT 频谱、MFCC 音色指纹、RMS 响度能量和 BPM 节拍速度。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["stft", "短时傅里叶频谱（STFT）"],
                    ["mfcc", "音色指纹（MFCC）"],
                    ["rms", "音量能量（RMS）"],
                    ["tempo", "节拍速度估算（BPM）"],
                ],
            },
            {
                "id": "fx",
                "name": "音频变速与重采样时间换算",
                "description": "不改变音调地把音频加速/减速（时间拉伸），以及统一不同音频的采样率并把“帧号”换算回“秒数”。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["stretch", "不变调变速（Time Stretch）"],
                    ["resample", "重采样与帧→秒换算"],
                    ["time", "时间轴换算"],
                ],
            },
        ],
        "cases": {
            "librosa-import-probe": {
                "title": "环境自检：确认 librosa 成功导入并查看当前版本号",
                "goal": "`librosa` 依赖 `scipy`、`numba`、`soundfile` 等一系列科学计算和底层音频解码库。动手写语音或音乐分析脚本前，先跑一遍导入探针，确认版本号且没有底层动态库缺失。",
                "result_summary": "成功导入 `librosa` 并打印当前版本号；若环境未装则优雅打印 `SKIP_EXTERNAL`。",
                "explain": [
                    {
                        "target": "import librosa 版本确认",
                        "text": "`librosa` 0.10.x 起把部分老接口（如 `beat.tempo` → `feature.tempo`）做了迁移，先确认版本号能避免查错文档。",
                    },
                    {
                        "target": "延迟编译（numba JIT）提示",
                        "text": "首次导入或首次调用部分特征提取函数时，`numba` 可能需要额外 1～2 秒做编译预热，后续调用就会飞快。",
                    },
                    {
                        "target": "无外网、无音频文件即可完成环境校验",
                        "text": "适合放在语音 AI 或音视频流水线的启动检查里。",
                    },
                ],
                "modify": [
                    {
                        "change": "顺手检查 `soundfile` 和 `ffmpeg` 是否可用（读取 MP3/M4A 常用）",
                        "how": "加一句 `import soundfile; print('sf=', soundfile.__version__, 'ffmpeg=', shutil.which('ffmpeg'))`。",
                    },
                    {
                        "change": "打印 `librosa.show_versions()` 排查复杂依赖冲突",
                        "how": "遇到奇怪报错时调用 `librosa.show_versions()` 一次性列出 `numpy`/`scipy`/`numba`/`soundfile` 全家桶版本。",
                    },
                ],
                "limits": "能导入 `librosa` 就能处理内存里的 NumPy 波形与标准 WAV；但要直接解码 MP3、M4A、AAC 等压缩音频文件，本机往往还需要额外安装 `ffmpeg` 或对应 `audioread` 后端。",
            },
            "load-synthetic-wav": {
                "title": "用代码合成一段 WAV 音频并用 librosa.load() 读回成波形数组",
                "goal": "学音频处理不用满世界找测试 MP3！用 NumPy 造一段标准正弦波写进临时 `.wav` 文件，再用 `y, sr = librosa.load(path)` 读回来，立刻搞懂音频在 Python 里就是“一维浮点数组 `y` + 采样率 `sr`”。",
                "result_summary": "合成临时 WAV 文件后经 `librosa.load` 读回，验证波形数组非空、为一维浮点向量且采样率符合预期。",
                "explain": [
                    {
                        "target": "y, sr = librosa.load(path) 的两个核心返回值",
                        "text": "`y` 是归一化到 `[-1.0, 1.0]` 的一维 NumPy 波形振幅数组，`sr`（Sample Rate）是每秒采样点数（`librosa` 默认会自动重采样成 `22050` Hz 并混成单声道）。",
                    },
                    {
                        "target": "音频时长怎么算？len(y) / sr",
                        "text": "比如 `sr=22050`、数组长度 `44100`，就代表这段音频正好 2.0 秒长，简洁直观。",
                    },
                    {
                        "target": "想保持文件原始采样率记得传 sr=None",
                        "text": "做语音识别（ASR，常用 16000 Hz）或高保真音乐分析（44100/48000 Hz）时，传 `sr=None` 保留原采样率，或直接传 `sr=16000` 一步转成 Whisper 所需格式！",
                    },
                ],
                "modify": [
                    {
                        "change": "只读取长音频里的第 10 秒到第 15 秒（省内存）",
                        "how": "调用 `y, sr = librosa.load(path, offset=10.0, duration=5.0)`，只解码需要的 5 秒片段。",
                    },
                    {
                        "change": "保留双声道立体声而不是默认合并成单声道",
                        "how": "传入 `mono=False`，此时返回的 `y` 形状会变成 `(2, N)`（左声道和右声道）。",
                    },
                ],
                "limits": "读写 WAV 依赖 `soundfile`（或回退到 `audioread`）；另外注意 `librosa.load` 默认会把任意采样率的音频偷偷重采样成 `22050` Hz，如果对原始采样率敏感务必显式指定 `sr=` 参数。",
            },
            "stft-magnitude": {
                "title": "算短时傅里叶频谱（STFT）：把一维声波拆成“时间 × 频率”的二维能量图",
                "goal": "直接盯着一维波形图，人眼和 AI 都很难分辨“此刻有哪些高音和低音”。用 `librosa.stft(y)` 把音频切成一小段一小段做傅里叶变换，再取绝对值 `np.abs(...)` 得到幅度谱，就能看清每一瞬间各个频率有多强。",
                "result_summary": "对合成波形计算 `librosa.stft`，取 `np.abs(D)` 得到二维幅度谱矩阵并验证其 `(频率点数, 帧数)` 形状正常。",
                "explain": [
                    {
                        "target": "D = librosa.stft(y) 返回复数谱，np.abs(D) 取幅度",
                        "text": "STFT 输出的是复数矩阵（含“能量大小”和“相位”两部分）；做画图、降噪或 AI 分类时通常先用 `np.abs(D)` 拿到实数幅度谱。",
                    },
                    {
                        "target": "矩阵形状 (1 + n_fft // 2, T) 的含义",
                        "text": "默认窗口 `n_fft=2048` 时，纵轴有 `1025` 个从低频到高频的频率点，横轴 `T` 是时间帧数（默认每移动 `hop_length=512` 个采样点切一帧）。",
                    },
                    {
                        "target": "时间分辨率 vs 频率分辨率的经典权衡",
                        "text": "窗口 `n_fft` 越大，音高频率分得越细，但时间切得越粗；语音分析常用 `n_fft=512/1024`，音乐分析常用 `2048/4096`。",
                    },
                ],
                "modify": [
                    {
                        "change": "把线性幅度转成人耳更习惯的分贝（dB）刻度，方便画频谱图",
                        "how": "调用 `S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)`，这样弱音细节也能在热力图里看得清清楚楚。",
                    },
                    {
                        "change": "用逆变换 `librosa.istft(D)` 把修改过的复数谱还原回可播放的声音",
                        "how": "在复数谱上把某些噪声频段乘以 `0` 后，调 `y_clean = librosa.istft(D_filtered)` 即可合成新音频。",
                    },
                ],
                "limits": "`n_fft` 和 `hop_length` 参数直接影响时间与频率分辨率的取舍；另外取完 `np.abs(D)` 后丢掉了相位信息，若想从幅度谱反推声音需使用 Griffin-Lim 算法估算相位，音质会有损耗。",
            },
            "mfcc-features": {
                "title": "提取 MFCC 音色特征矩阵：语音识别、声纹区分与情绪分类的经典输入",
                "goal": "原始 STFT 频谱动辄上千维，既冗余又不贴合人耳对低频敏感、高频迟钝的听觉特性。用 `librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)` 把声音浓缩成 13～40 维紧凑的“音色指纹矩阵”，传统机器学习和轻量化音频模型都最爱吃它。",
                "result_summary": "从合成波形成功提取 MFCC 矩阵，验证其形状为 `(n_mfcc, T)` 且数值有限无 `NaN`。",
                "explain": [
                    {
                        "target": "什么是 MFCC（梅尔频率倒谱系数）？",
                        "text": "它先按人耳听觉曲线（Mel 刻度）把频谱压缩，再做对数和余弦变换，抽出最能代表“音色/发音轮廓”的前 `n_mfcc` 个核心数字（语音常用 13 维，音乐常用 20 维）。",
                    },
                    {
                        "target": "输出形状 (n_mfcc, T)",
                        "text": "每一列代表这一小帧音频的音色向量；如果要把一整段音频喂给 `scikit-learn` 分类器，常沿着时间轴求均值和标准差得到固定长度向量。",
                    },
                    {
                        "target": "对音量变化有一定鲁棒性",
                        "text": "去掉第 0 维能量项后，主要刻画声道形状和音色纹理，同一个人轻声说和大声说提取出的 MFCC 依然很像。",
                    },
                ],
                "modify": [
                    {
                        "change": "额外拼上一阶/二阶差分（Delta），捕捉声音随时间的变化动态",
                        "how": "调用 `delta = librosa.feature.delta(mfcc)` 和 `delta2 = librosa.feature.delta(mfcc, order=2)` 后沿行方向拼接成 3 倍特征。",
                    },
                    {
                        "change": "给深度学习模型（CNN/Transformer）改提更细腻的梅尔频谱（Log-Mel）",
                        "how": "改用 `S = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=80)` 再 `librosa.power_to_db(S)`，这是 Whisper 等现代语音大模型的标准输入。",
                    },
                ],
                "limits": "输入音频需要足够长度（至少接近或大于默认 `n_fft=2048` 采样点，否则会触发警告或边界填充失真）；在超短语音片段上请适当调小 `n_fft`。",
            },
            "rms-energy": {
                "title": "计算逐帧音量能量（RMS）：一键找出音频里的静音段、停顿和高潮点",
                "goal": "剪口播视频去气口静音、给字幕对齐找说话停顿，或者检测音频里有没有声音，最靠谱的基础指标就是逐帧均方根能量（RMS）。用 `librosa.feature.rms(y=y)` 就能拿到每一帧的响度曲线。",
                "result_summary": "对合成波形计算 `librosa.feature.rms`，验证输出为形状 `(1, T)` 的正值能量曲线。",
                "explain": [
                    {
                        "target": "RMS（Root Mean Square，均方根能量）",
                        "text": "把每一帧里所有采样点平方求和、求平均再开根号——它直接反映这一小段时间里声音有多响，比单看某一个瞬时峰值稳得多。",
                    },
                    {
                        "target": "形状 (1, T)，用 rms[0] 取一维响度曲线",
                        "text": "拿到一维数组后，设一个阈值（比如最大值的 5%）就能瞬间标出哪些帧在说话、哪些帧是静音停顿。",
                    },
                    {
                        "target": "配合 frames_to_time 直接拿到静音起止秒数",
                        "text": "把低于阈值的帧下标传给 `librosa.frames_to_time(...)`，就能精确切出每一句台词的时间戳。",
                    },
                ],
                "modify": [
                    {
                        "change": "一键切出所有非静音说话片段（连自己写阈值循环都省了）",
                        "how": "直接调用 `intervals = librosa.effects.split(y, top_db=30)`，直接返回所有有声片段的起止采样点区间。",
                    },
                    {
                        "change": "按分贝（dB）刻度查看动态范围",
                        "how": "调用 `rms_db = librosa.amplitude_to_db(rms, ref=np.max)`，安静段会清晰落在 `-40 dB` 以下。",
                    },
                ],
                "limits": "纯静音段的 RMS 接近于 0；如果在背景空调/电流底噪较大的录音里直接用固定绝对阈值切静音，很容易把底噪误判成说话声，建议按相对峰值分贝（`top_db`）或先降噪再检测。",
            },
            "tempo-beat": {
                "title": "自动估算音乐节拍速度（BPM / Tempo），给剪辑卡点或曲库打标",
                "goal": "做视频自动卡点剪辑、健身歌单分类或音乐推荐时，第一步往往是算出这首歌每分钟多少拍（BPM）。用 `librosa.feature.tempo`（兼容旧版 `beat.tempo`）就能直接从音频波形里估出主节拍速度。",
                "result_summary": "对测试音频运行节拍估算，成功返回正数 BPM 数值（兼容新老版本接口）。",
                "explain": [
                    {
                        "target": "librosa.feature.tempo（0.10+）与 beat.tempo（旧版）",
                        "text": "内部先算出声音能量突变的“起音包络（Onset Strength）”，再通过自相关分析找出周期性最强的节奏间隔，折算成每分钟拍数（BPM）。",
                    },
                    {
                        "target": "同时拿节拍点时间（卡点剪辑必备）",
                        "text": "如果不仅想要速度数字，还想知道每一拍具体落在第几秒，可以直接用 `tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)`。",
                    },
                    {
                        "target": "纯正弦波没有鼓点，但算法仍会给出数学估计值",
                        "text": "在合成纯音上测试只为验证 API 可跑通；真实带鼓点节奏的音乐上估算结果才具有听觉意义。",
                    },
                ],
                "modify": [
                    {
                        "change": "拿到真实音乐每一拍的精确秒数列表，用来给视频做自动卡点",
                        "how": "调用 `tempo, beats = librosa.beat.beat_track(y=y, sr=sr)`，再 `beat_times = librosa.frames_to_time(beats, sr=sr)`。",
                    },
                    {
                        "change": "避免把 120 BPM 误估成一半（60）或两倍（240）",
                        "how": "传入合理的先验起始速度 `start_bpm=120.0`（或针对电子/慢歌分别设定区间），能显著减少倍频/半频误判。",
                    },
                ],
                "limits": "在缺乏明显鼓点/起音变化的合成正弦波或自由节奏纯人声上，算法依然会返回一个数字，但并无真实节拍意义；即使在真实音乐上也偶尔会出现“倍速/半速”（如 70 vs 140 BPM）偏差。",
            },
            "time-stretch-effect": {
                "title": "不变调变速（time_stretch）：把音频 1.5 倍速加快，声音不变成“花栗鼠”",
                "goal": "如果直接改采样率把音频加快 1.5 倍，人声会变得尖细像花栗鼠一样搞笑！用 `librosa.effects.time_stretch(y, rate=1.5)` 通过相位声码器在频域里重排时间，加速 1.5 倍后时长缩短为 2/3，而音高保持原样不变。",
                "result_summary": "以 `rate=1.5` 对合成音频做不变调加速，验证输出波形长度按比例缩短（约为原长的 2/3）。",
                "explain": [
                    {
                        "target": "rate > 1.0 加快变短，rate < 1.0 放慢变长",
                        "text": "`rate=1.5` 表示播放速度变为 1.5 倍（总时长缩到原来的 `1/1.5 ≈ 66.7%`）；`rate=0.8` 则放慢到 80%（总时长拉长到 1.25 倍）。",
                    },
                    {
                        "target": "底层原理：相位声码器（Phase Vocoder）",
                        "text": "它先做 STFT 拆成频谱，在时间轴上插值拉伸帧数并保持各频率的相位连续性，再逆变换回波形，从而把“速度”和“音高”解耦。",
                    },
                    {
                        "target": "做语音数据集增强（Data Augmentation）很常用",
                        "text": "训练语音识别或关键词唤醒模型时，把原录音做 0.9x 和 1.1x 轻微变速，能立刻把训练样本量翻倍并增强抗语速变化能力。",
                    },
                ],
                "modify": [
                    {
                        "change": "反过来：保持时长不变，只把声音升高或降低 2 个半音（变调）",
                        "how": "调用同家族的 `librosa.effects.pitch_shift(y, sr=sr, n_steps=2)`（正数升调、负数降调）。",
                    },
                    {
                        "change": "把加速后的波形保存成新 WAV 文件试听",
                        "how": "调用 `soundfile.write('fast.wav', y_fast, sr)` 即可落盘播放。",
                    },
                ],
                "limits": "相位声码器在大幅变速（比如 `rate > 2.0` 或 `< 0.5`）时容易引入轻微金属回声或瞬态发糊（鼓点变软）；对商业播客/视频配音要求极高音质时，可对比专用引擎如 Rubber Band。",
            },
            "resample-and-frames-to-time": {
                "title": "音频重采样（resample）+ 把频谱“帧号”精准换算成“秒数”",
                "goal": "语音模型（如 Whisper）常硬性要求 16000 Hz 采样率，而录音文件往往是 44100 或 48000 Hz；另外做完 STFT/RMS 后拿到的都是“第 35 帧”，怎么知道它对应第几秒？本案例一次把 `resample` 和 `frames_to_time` 两个高频换算讲透。",
                "result_summary": "将波形从原采样率重采样到目标采样率，并用 `librosa.frames_to_time` 把帧索引准确换算成递增的秒数时间轴数组。",
                "explain": [
                    {
                        "target": "librosa.resample(y, orig_sr=..., target_sr=...)",
                        "text": "自动带抗混叠滤波把波形重新采样到目标频率，例如从 `22050` Hz 降到 `16000` Hz，总时长不变而数组长度按 `target_sr / orig_sr` 等比缩放。",
                    },
                    {
                        "target": "librosa.frames_to_time(frames, sr=..., hop_length=...)",
                        "text": "换算公式是 `frame_index * hop_length / sr`；只要记住 STFT/MFCC/RMS 用的是什么 `hop_length`（默认 512），就能把任意特征帧精准映射回视频/字幕时间轴。",
                    },
                    {
                        "target": "对应还有 samples_to_time 与 time_to_frames",
                        "text": "这组换算函数让你在“秒数 ↔ 采样点 ↔ 特征帧”三个坐标系之间自由穿梭，绝不算错偏移。",
                    },
                ],
                "modify": [
                    {
                        "change": "追求极速重采样（适合实时语音流）",
                        "how": "传 `res_type='kaiser_fast'` 或 `'polyphase'`，在保持不错音质的同时大幅降低重采样耗时。",
                    },
                    {
                        "change": "反过来：把已知的字幕秒数 `[1.5, 3.2]` 转成对应的特征帧号",
                        "how": "调用 `librosa.time_to_frames([1.5, 3.2], sr=sr, hop_length=512)`。",
                    },
                ],
                "limits": "重采样默认开启高质量抗混叠滤波以防止高频折返失真，处理几小时长录音时会有一定 CPU 开销；另外调用 `frames_to_time` 时务必确保传入的 `sr` 和 `hop_length` 与提特征时完全一致，否则时间轴会整体漂移。",
            },
        },
    },
    "ai-ml-engineering/opencv-python": {
        "taxonomy": [
            {
                "id": "env",
                "name": "环境与 OpenCV 版本自检",
                "description": "确认 `cv2` 成功导入并查看版本号，检查无头服务器环境下是否就绪。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["probe", "版本探活"],
                ],
            },
            {
                "id": "io",
                "name": "图片读写往返（imread / imwrite）",
                "description": "把 NumPy 数组保存成 PNG 图片，再从磁盘原样读回来核对尺寸与像素。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["rw", "写入与读取图片"],
                ],
            },
            {
                "id": "proc",
                "name": "五大高频图像处理操作",
                "description": "计算机视觉最常用的基础工具箱：彩图转灰度、缩放与高斯模糊、黑白二值化、Canny 边缘提取，以及找物体外轮廓。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["color", "色彩空间转换（灰度）"],
                    ["filter", "模糊降噪与尺寸缩放"],
                    ["edge", "Canny 边缘检测"],
                    ["thresh", "黑白二值化"],
                    ["contour", "查找物体轮廓"],
                ],
            },
            {
                "id": "video",
                "name": "视频采集与深度推理接口结构（无设备/模型安全跳过）",
                "description": "了解 `VideoCapture` 读摄像头/视频流和 `cv2.dnn` 加载 ONNX 模型的核心结构，在无摄像头/无权重环境下诚实跳过。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["cap", "视频与摄像头接口"],
                    ["dnn", "DNN 推理模块"],
                ],
            },
        ],
        "cases": {
            "cv2-import-probe": {
                "title": "环境自检：确认 OpenCV（cv2）成功导入并打印版本号",
                "goal": "OpenCV 的包名是 `opencv-python`（无界面服务器常装 `opencv-python-headless`），但代码里导入名却是 `cv2`。动手写图像脚本前先跑一遍导入探针，确认版本号且没有缺失系统动态库。",
                "result_summary": "成功导入 `cv2` 并打印当前版本号；若未安装则优雅打印 `SKIP_EXTERNAL`。",
                "explain": [
                    {
                        "target": "pip 装 opencv-python，代码里 import cv2",
                        "text": "这是 Python 生态最经典的“包名和导入名不一致”案例；看到 `cv2.__version__` 正常打出（通常是 `4.x`）就说明核心 C++ 引擎已就绪。",
                    },
                    {
                        "target": "无界面 Linux 服务器首选 opencv-python-headless",
                        "text": "如果你只做后台图像处理、不弹 `cv2.imshow` 窗口，装 `headless` 版能省掉 `libGL.so` 等一堆桌面 GUI 依赖报错。",
                    },
                    {
                        "target": "OpenCV 的图像本质就是 NumPy 数组",
                        "text": "所有图像在 `cv2` 里都是 `dtype=uint8` 的 NumPy `ndarray`，因此可以直接和 NumPy 切片、PyTorch、Matplotlib 无缝配合。",
                    },
                ],
                "modify": [
                    {
                        "change": "查看当前 OpenCV 编译时开启了哪些硬件加速与编解码器（如 FFmpeg、CUDA）",
                        "how": "打印 `cv2.getBuildInformation()` 里的 `FFMPEG` 或 `CUDA` 相关行即可查清。",
                    },
                    {
                        "change": "确认装的是不是无头版本（是否支持弹窗）",
                        "how": "检查 `cv2.getBuildInformation()` 中 `GUI:` 一栏是否为 `NONE`。",
                    },
                ],
                "limits": "能导入 `cv2` 代表图像处理算法可用，但弹窗函数（`cv2.imshow`、`cv2.waitKey`）依赖系统桌面图形后端，在纯命令行 SSH 或 Docker 容器里调用会报错。",
            },
            "imread-imwrite-fixture": {
                "title": "图片读写往返：把 NumPy 图像保存成 PNG，再用 imread 完整读回",
                "goal": "用 `cv2.imwrite` 把代码画出来或处理好的图像存到磁盘，再用 `cv2.imread` 读回来核对尺寸 `(高, 宽, 3)` 和像素值，掌握 OpenCV 最基础的文件输入输出闭环。",
                "result_summary": "构造 `32×48` 三通道纯色图写入临时 PNG，再用 `cv2.imread` 读回，断言 `shape == (32, 48, 3)` 且像素值一致。",
                "explain": [
                    {
                        "target": "OpenCV 的第一大铁律：通道顺序是 BGR 而不是 RGB！",
                        "text": "普通图库（PIL、Matplotlib）按红绿蓝（RGB）排通道，而 OpenCV 历史原因按蓝绿红（BGR）排：`(255, 0, 0)` 是纯蓝，`(0, 0, 255)` 才是纯红！",
                    },
                    {
                        "target": "cv2.imread 找不到文件时不会报错，而是静默返回 None",
                        "text": "这是新手最高频踩的坑：路径写错后 `imread` 返回 `None`，直到下一行取 `img.shape` 才报 `AttributeError`。务必养成读完立刻 `assert img is not None` 的习惯。",
                    },
                    {
                        "target": "PNG 无损保存确保像素一字不差",
                        "text": "保存为 `.png` 是无损压缩，读回来的每个像素值与写入前完全相等；若存 `.jpg` 则会有有损压缩偏差。",
                    },
                ],
                "modify": [
                    {
                        "change": "解决 Windows / 部分环境下 `cv2.imread` 遇到中文文件路径返回 `None` 的坑",
                        "how": "读取改用 `cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)`，写入改用 `cv2.imencode('.png', img)[1].tofile(path)`。",
                    },
                    {
                        "change": "保存带透明背景的 4 通道 PNG（BGRA）",
                        "how": "构造 4 通道数组并在读取时传 `cv2.imread(path, cv2.IMREAD_UNCHANGED)` 保留 Alpha 透明通道。",
                    },
                ],
                "limits": "`cv2.imread` 与 `cv2.imwrite` 底层在部分平台（尤其是 Windows）对含中文字符的路径支持不佳，跨平台项目处理中文路径时请优先使用 `np.fromfile` + `cv2.imdecode` 方案。",
            },
            "cvtcolor-bgr-gray": {
                "title": "用 cvtColor 把彩色 BGR 图转成单通道灰度图（多数视觉算法的前置步骤）",
                "goal": "做边缘检测、OCR 文字识别或二值化之前，彩色信息往往既占内存又添干扰，第一步通常是把 3 通道彩图压成 1 通道黑白灰度图。用 `cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)` 一行搞定。",
                "result_summary": "将 `16×16×3` 纯蓝 BGR 图像转换为二维灰度图，验证输出形状降为 `(16, 16)` 且符合人眼加权灰度值。",
                "explain": [
                    {
                        "target": "形状从 (H, W, 3) 变成二维 (H, W)",
                        "text": "每个像素从 3 个数（蓝、绿、红）合并成 1 个 0～255 的亮度值，数据量直接降为 1/3。",
                    },
                    {
                        "target": "不是简单取三通道平均，而是按人眼敏感度加权",
                        "text": "公式近似 $0.299R + 0.587G + 0.114B$：人眼对绿色最敏感、对蓝色最不敏感，因此纯蓝 `(255, 0, 0)` 转灰度后亮度只有约 29，而不是 85。",
                    },
                    {
                        "target": "同样靠 cvtColor 解决与 Matplotlib/PIL 混用时的“蓝红互换”",
                        "text": "要把 OpenCV 图片交给 Matplotlib 显示或 PIL 保存前，调一句 `cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)` 就不会人物脸色发蓝了。",
                    },
                ],
                "modify": [
                    {
                        "change": "从磁盘读图时一步直接读成灰度图（省去额外转换）",
                        "how": "直接写 `gray = cv2.imread(path, cv2.IMREAD_GRAYSCALE)`。",
                    },
                    {
                        "change": "转换到 HSV 色彩空间，方便按颜色（比如“找出画面里所有红色区域”）做抠图",
                        "how": "调用 `hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)`，再配合 `cv2.inRange` 按色相范围筛颜色。",
                    },
                ],
                "limits": "务必牢记 OpenCV 默认输入通道顺序是 `BGR` 而不是 `RGB`；如果不小心把 PIL 读出来的 `RGB` 图传给 `COLOR_BGR2GRAY`，红蓝权重会对调导致灰度亮度略有偏差。",
            },
            "gaussian-blur": {
                "title": "用 GaussianBlur 给图像做高斯模糊：先柔化噪点，再做边缘或阈值检测",
                "goal": "手机拍的照片或扫描件总带着细碎的颗粒噪点，直接跑边缘检测会检出一堆密密麻麻的假线条。先用 `cv2.GaussianBlur(img, (5, 5), 0)` 做一次轻量高斯平滑，能把高频颗粒抹掉同时保住主要轮廓。",
                "result_summary": "对 `32×32` 含白色方块的测试图应用高斯模糊，验证输出与原图尺寸完全一致且边缘像素产生平滑过渡。",
                "explain": [
                    {
                        "target": "核大小 (ksize_w, ksize_h) 必须是正奇数（如 (3, 3)、(5, 5)）",
                        "text": "高斯核必须有唯一的正中心像素（比如 5×5 的中心是第 3 行第 3 列），如果手误传了偶数 `(4, 4)`，OpenCV 会直接报错。",
                    },
                    {
                        "target": "sigmaX=0 表示由核大小自动推算标准差",
                        "text": "传 `0` 最省心，核越大画面越糊、去噪越强，但也越容易把细小文字或窄线条糊没。",
                    },
                    {
                        "target": "输出尺寸与原图保持完全一致",
                        "text": "OpenCV 会自动在图像四周做镜像填充，不用担心卷积后图片缩水一圈。",
                    },
                ],
                "modify": [
                    {
                        "change": "专门去除老照片或扫描件上的黑白“椒盐噪点”（小黑点/小白点）",
                        "how": "改用中值滤波 `cv2.medianBlur(img, 5)`，去孤立噪点比高斯模糊更干净且边缘不发虚。",
                    },
                    {
                        "change": "既想磨皮降噪，又想死保物体清晰锐利的边缘",
                        "how": "改用双边滤波 `cv2.bilateralFilter(img, d=9, sigmaColor=75, sigmaSpace=75)`。",
                    },
                ],
                "limits": "高斯核尺寸必须为正奇数（或传 `(0, 0)` 并显式指定正数 `sigmaX`）；模糊强度过大会丢失细微边缘和文字笔画，需结合下游任务调参。",
            },
            "resize-image": {
                "title": "用 cv2.resize() 缩放图像尺寸（避开“宽和高顺序写反”的经典坑）",
                "goal": "把大图缩成缩略图，或者把不同分辨率的图片统一缩成神经网络要求的固定尺寸，全靠 `cv2.resize()`。本案例把 `40×60`（高 40、宽 60）的图缩成 `(30, 20)`，顺便帮你牢记 OpenCV 与 NumPy 长宽顺序相反的铁律。",
                "result_summary": "将 `shape=(40, 60, 3)` 的图像缩放到目标尺寸 `(width=30, height=20)`，验证输出 NumPy 形状精确为 `(20, 30, 3)`。",
                "explain": [
                    {
                        "target": "最容易踩的坑：NumPy 是 (高, 宽)，cv2.resize 是 (宽, 高)！",
                        "text": "输入图 `img.shape` 是 `(40, 60, 3)` 表示高 40、宽 60；传给 `cv2.resize(img, (30, 20))` 时第一个数是目标宽度 `30`、第二个数是目标高度 `20`，结果 `out.shape` 变成 `(20, 30, 3)`。",
                    },
                    {
                        "target": "按缩放用途选对插值算法（interpolation）",
                        "text": "缩小图片首选 `cv2.INTER_AREA`（最清晰、无锯齿摩尔纹）；放大图片首选 `cv2.INTER_CUBIC` 或 `cv2.INTER_LINEAR`；放大二值掩码图选 `cv2.INTER_NEAREST` 防止边缘变灰。",
                    },
                    {
                        "target": "不想自己算宽高？可以直接按比例缩放",
                        "text": "把目标尺寸传成 `(0, 0)` 并指定 `fx=0.5, fy=0.5`，就能稳稳按 50% 等比缩小，绝不拉扁变形。",
                    },
                ],
                "modify": [
                    {
                        "change": "保持长宽比把任意图片缩到“最长边不超过 1024 像素”",
                        "how": "先算 `h, w = img.shape[:2]; scale = min(1024 / max(h, w), 1.0)`，再调 `cv2.resize(img, (0, 0), fx=scale, fy=scale, interpolation=cv2.INTER_AREA)`。",
                    },
                    {
                        "change": "给图像分类模型缩成正方形且不变形（补黑边 Letterbox）",
                        "how": "先等比缩放让长边贴合目标尺寸，再用 `cv2.copyMakeBorder` 在短边两侧对称补黑边。",
                    },
                ],
                "limits": "强行把小图大幅放大只能靠插值猜测像素，不可避免会变模糊失真；若不保持原长宽比直接硬塞目标 `(w, h)`，画面会被拉扁或拉长。",
            },
            "canny-edges": {
                "title": "用 Canny 边缘检测勾勒出图像里的清晰线条轮廓",
                "goal": "想把一张照片或文档的边界线抽出来，用于文档切边、车道线检测或草图提取？`cv2.Canny(gray, low, high)` 是计算机视觉界经久不衰的经典边缘提取算法，直接吐出一张黑底白线的干净边缘图。",
                "result_summary": "在 `64×64` 画布上绘制白色矩形框并运行 `cv2.Canny`，成功提取出仅含 `0` 和 `255` 的二值边缘图且边缘像素非空。",
                "explain": [
                    {
                        "target": "双阈值（threshold1, threshold2）的聪明之处",
                        "text": "梯度高于高阈值的像素确定是强边缘，低于低阈值的直接丢弃，介于两者之间的弱边缘**只有跟强边缘连着才保留**——这样既能滤掉孤立噪点，又能防止线条断成虚线。",
                    },
                    {
                        "target": "为什么通常在 Canny 之前先做一次灰度 + 高斯模糊？",
                        "text": "Canny 对像素亮度突变非常敏感，实际照片里先做一遍 `GaussianBlur` 能大幅减少杂乱的背景碎线。",
                    },
                    {
                        "target": "输出是一张干净的 0/255 单通道图",
                        "text": "`255` 代表检测到的白色边缘线条，`0` 代表黑色背景，非常适合直接交给霍夫直线检测或轮廓查找。",
                    },
                ],
                "modify": [
                    {
                        "change": "根据图片自身亮度中位数自动估算 Canny 双阈值（免手工瞎猜）",
                        "how": "算 `v = np.median(gray)`，设 `low = int(max(0, 0.66 * v))`、`high = int(min(255, 1.33 * v))`。",
                    },
                    {
                        "change": "按经验比例快速手工微调阈值",
                        "how": "通常保持 `high` 是 `low` 的 2～3 倍（如 `50, 150` 或 `100, 200`）；噪点线太多就整体调高，线条断了就整体调低。",
                    },
                ],
                "limits": "Canny 对高低阈值非常敏感，不同光照和对比度的图片用同一组固定阈值效果可能天差地别；复杂纹理背景（如草地、树叶）下容易检出大量无意义碎边。",
            },
            "threshold-binary": {
                "title": "用 cv2.threshold() 做黑白二值化：一刀把图像分成纯黑背景和纯白前景",
                "goal": "做文字 OCR 预处理、条码识别或零件计数时，把灰蒙蒙的 256 级灰度图变成“非黑即白”的纯二值图（只有 0 和 255），能让后续轮廓查找和字符分割准确率大幅飙升。",
                "result_summary": "对包含 0～255 渐变值的 `16×16` 灰度图以阈值 `127` 执行 `THRESH_BINARY`，验证输出像素仅包含 `{0, 255}` 两级。",
                "explain": [
                    {
                        "target": "ret, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)",
                        "text": "规则极其直白：凡是亮度 `> 127` 的像素一律变成 `255`（纯白），`≤ 127` 的一律变成 `0`（纯黑）；返回的第一个值 `ret` 是实际生效的阈值。",
                    },
                    {
                        "target": "THRESH_BINARY_INV 可一键反色（黑底白字）",
                        "text": "OpenCV 的 `findContours` 默认把“白色”当物体、“黑色”当背景；处理白纸黑字的文档时用 `THRESH_BINARY_INV` 就能把文字翻成白色前景。",
                    },
                    {
                        "target": "不用手猜 127：叠加 Otsu 大津自动阈值",
                        "text": "把标志位改成 `cv2.THRESH_BINARY + cv2.THRESH_OTSU`（阈值传 `0`），算法会自动分析直方图双峰挑出最佳分割点。",
                    },
                ],
                "modify": [
                    {
                        "change": "开启 Otsu 全自动找最佳全局阈值",
                        "how": "调用 `ret, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)`，`ret` 会告诉你自动算出的阈值。",
                    },
                    {
                        "change": "处理有阴影或光照不均匀的手机拍文档照片",
                        "how": "改用局部自适应阈值 `cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)`，按每个小局部的亮度动态切黑白。",
                    },
                ],
                "limits": "全局固定阈值（如 `127`）只适合光照均匀的场景；如果照片一侧被台灯照得很亮、另一侧在阴影里，一刀切会把暗处文字整片糊黑，必须改用 `adaptiveThreshold`。",
            },
            "find-contours-simple": {
                "title": "用 cv2.findContours() 找出黑白图里所有物体的边界轮廓",
                "goal": "二值化把前景物体抠白之后，怎么数出画面里有几个物体、每个物体多大、坐标框在哪？用 `cv2.findContours` 一行就能把每个独立白色区域的边界点集全抓出来，进而算面积、画外接框。",
                "result_summary": "在 `80×80` 黑底图上画一个实心白色矩形并运行 `cv2.findContours`，验证至少检出 1 个完整轮廓。",
                "explain": [
                    {
                        "target": "contours, hierarchy = cv2.findContours(img, mode, method)",
                        "text": "`contours` 是一个列表，每一项代表一个独立物体的边界坐标点集；`hierarchy` 记录轮廓之间的父子嵌套关系（比如甜甜圈外圈套着内孔）。",
                    },
                    {
                        "target": "RETR_EXTERNAL（只找最外框）与 CHAIN_APPROX_SIMPLE（压缩冗余点）",
                        "text": "`RETR_EXTERNAL` 忽略物体内部孔洞只抓外轮廓；`CHAIN_APPROX_SIMPLE` 把一条直线上中间几十个点压缩成首尾两个端点（矩形只存 4 个角点），既省内存又快。",
                    },
                    {
                        "target": "OpenCV 4 返回 2 个值（旧版 3.x 返回 3 个值）",
                        "text": "现代 OpenCV 4.x 统一返回 `(contours, hierarchy)` 两个元素，不再返回修改后的图像；抄老教程遇到解包报错 `too many values to unpack` 就是这个原因。",
                    },
                ],
                "modify": [
                    {
                        "change": "给每个检出的物体算面积并画出绿色外接矩形框",
                        "how": "遍历 `for cnt in contours:`，过滤 `if cv2.contourArea(cnt) > 100:`，用 `x, y, w, h = cv2.boundingRect(cnt)` 拿到坐标后 `cv2.rectangle(canvas, (x, y), (x+w, y+h), (0, 255, 0), 2)`。",
                    },
                    {
                        "change": "按面积从大到小排序，直接找出画面里最大的主物体（如扫描文档纸张）",
                        "how": "写 `biggest = max(contours, key=cv2.contourArea)`。",
                    },
                ],
                "limits": "`findContours` 要求输入是单通道二值图（默认白色为前景、黑色为背景），直接传彩色图会报错；另外在极老版本（OpenCV 3.x）中该函数会原地修改输入图且返回 3 元组，跨版本注意区分。",
            },
            "videocapture-structure-skip": {
                "title": "认识 VideoCapture 视频/摄像头读取接口（无摄像头环境安全探测）",
                "goal": "不管是要打开笔记本前置摄像头做实时识别，还是把一段 `.mp4` 视频逐帧拆出来送给 AI 分析，OpenCV 里用的都是同一个类：`cv2.VideoCapture`。本案例在无摄像头环境下安全检查其核心方法清单，避免在服务器里强开硬件报错。",
                "result_summary": "验证 `cv2.VideoCapture` 具备 `isOpened`、`read`、`release`、`get`、`set` 五个核心接口方法，无摄像头环境安全通过。",
                "explain": [
                    {
                        "target": "一套接口通吃摄像头（0）与本地视频文件（'demo.mp4'）",
                        "text": "传整数 `0` 打开默认摄像头，传字符串 `'video.mp4'` 或 RTSP 直播流地址则读取视频文件，后面的逐帧读取循环完全一样。",
                    },
                    {
                        "target": "标准五步循环：isOpened → while read → 处理 → release",
                        "text": "先用 `cap.isOpened()` 确认打开成功，循环 `ret, frame = cap.read()` 拿每一帧直到 `ret` 为 `False`，最后务必 `cap.release()` 释放摄像头或文件句柄。",
                    },
                    {
                        "target": "get() 查帧率/分辨率，set() 跳到指定时间帧",
                        "text": "用 `cap.get(cv2.CAP_PROP_FPS)` 读帧率、`CAP_PROP_FRAME_COUNT` 读总帧数，用 `cap.set(cv2.CAP_PROP_POS_MSEC, 5000)` 直接跳到第 5 秒抽帧。",
                    },
                ],
                "modify": [
                    {
                        "change": "每隔 1 秒从本地 MP4 视频里抽一帧保存成图片",
                        "how": "算出 `fps = int(cap.get(cv2.CAP_PROP_FPS) or 30)`，循环读取时只在 `idx % fps == 0` 时调 `cv2.imwrite(f'frame_{idx}.jpg', frame)`。",
                    },
                    {
                        "change": "确保中途报错也能正确释放摄像头资源",
                        "how": "把读取循环放进 `try ... finally: cap.release()` 块里，防止摄像头指示灯一直常亮被占用。",
                    },
                ],
                "limits": "无物理摄像头或无图形/权限环境的容器里调用 `VideoCapture(0)` 会返回 `isOpened() == False`；另外读取部分特殊编码的 MP4/HEVC 视频依赖 OpenCV 内置的 FFmpeg 后端支持。",
            },
            "dnn-readnet-skip": {
                "title": "认识轻量化深度推理模块 cv2.dnn：不装 PyTorch 也能跑 ONNX 模型（无模型安全跳过）",
                "goal": "很多嵌入式设备或轻量桌面工具不想打包几个 GB 的 PyTorch，只想直接跑一个导出好的 `.onnx` 人脸检测或分类模型。OpenCV 自带 `cv2.dnn` 推理引擎就能零框架依赖跑推理；本案例检查模块可用性并在未提供模型文件时诚实跳过。",
                "result_summary": "验证 `cv2.dnn` 模块与 `readNet` 接口就绪；未配置 `OPENCV_DNN_MODEL` 时诚实打印跳过说明而不伪造推理结果。",
                "explain": [
                    {
                        "target": "cv2.dnn.readNet(model_path) 零深度学习框架依赖",
                        "text": "原生支持读取 ONNX、TensorFlow、Caffe、Darknet（YOLO）等格式的预训练模型，只装一个几十 MB 的 `opencv-python` 就能做端侧推理。",
                    },
                    {
                        "target": "标准推理三步曲：blobFromImage → setInput → forward",
                        "text": "先用 `cv2.dnn.blobFromImage` 把图片缩放、减均值并转成 4 维 NCHW 批次张量，再 `net.setInput(blob)`、`out = net.forward()` 拿到预测结果。",
                    },
                    {
                        "target": "环境变量 OPENCV_DNN_MODEL 控制真假运行",
                        "text": "没放模型文件时明确跳过不报错；把导出好的 `.onnx` 路径设给环境变量即可立刻实跑推理。",
                    },
                ],
                "modify": [
                    {
                        "change": "加载一个本地 ONNX 图像分类模型跑完整推理",
                        "how": "写 `net = cv2.dnn.readNetFromONNX('resnet.onnx'); blob = cv2.dnn.blobFromImage(img, 1/255.0, (224, 224), swapRB=True); net.setInput(blob); logits = net.forward()`。",
                    },
                    {
                        "change": "切换推理后端加速（如 OpenVINO 或 CUDA）",
                        "how": "加载网络后设置 `net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)` 与 `net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)`（或 CUDA）。",
                    },
                ],
                "limits": "没有提供实际模型权重文件时本案例仅校验模块结构并跳过；对于最新复杂架构（如动态尺寸 Transformer 或最新 opset 的 ONNX 模型），`cv2.dnn` 可能会报不支持某些算子，此时建议改用 `onnxruntime`。",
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

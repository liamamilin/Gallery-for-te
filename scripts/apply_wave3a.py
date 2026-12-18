#!/usr/bin/env python3
"""Wave 3A upgrade: api-serving (ray, sse-starlette, uvicorn, vllm) + model-loading-training (torch)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES: dict[str, dict] = {
    "api-serving/ray": {
        "taxonomy": [
            {
                "id": "tasks",
                "name": "分布式并行任务（@ray.remote 函数）",
                "description": "给普通 Python 函数贴一个装饰器，就能把单次计算或整批列表丢到多核/多机并行跑，拿回结果只需一句 `ray.get()`。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["basic", "单个远程任务"],
                    ["map", "批量并行执行"],
                ],
            },
            {
                "id": "actors",
                "name": "带状态的服务角色（Actor）",
                "description": "普通远程函数跑完就忘，而 Actor 像一个常驻后台的微服务对象——自己保存内部状态（如计数器、已加载模型），供多方并发调用。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["state", "有状态计数器 Actor"],
                ],
            },
            {
                "id": "objects",
                "name": "共享内存对象库与“谁先算完先取谁”",
                "description": "把大对象一次存进共享内存避免反复拷贝（`put`/`get`），并用 `ray.wait` 边算边收结果，不被最慢的那个任务拖住。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["put", "存入与读取对象"],
                    ["wait", "优先取最先完成的结果"],
                ],
            },
            {
                "id": "control",
                "name": "任务取消与细粒度 CPU 资源声明",
                "description": "随时强行叫停耗时过长的远程任务，或为轻量任务声明小数 CPU（如 `0.5` 核）提高机器并发利用率。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["cancel", "强制取消慢任务"],
                    ["resources", "按需声明 CPU 资源"],
                ],
            },
            {
                "id": "common",
                "name": "本地单机模式初始化",
                "description": "不用搭集群，直接在本机用固定核数一键拉起轻量 Ray 运行时。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["init", "本地初始化"],
                ],
            },
        ],
        "cases": {
            "ray-init-local": {
                "title": "免搭集群：用 ray.init() 在本机一键拉起轻量本地并行环境",
                "goal": "很多人以为用 Ray 必须先配一堆云服务器集群。其实开发和单机多核加速只需调一次 `ray.init(num_cpus=2, include_dashboard=False)`，几秒钟就能在本机启动完整调度底座，以后上集群代码几乎不用改。",
                "result_summary": "本地模式成功初始化 Ray，断言 `ray.is_initialized() is True` 并打印当前可用节点数。",
                "explain": [
                    {
                        "target": "num_cpus=2 限制本地测试占用的 CPU 核数",
                        "text": "显式指定核数能防止测试脚本把你整台笔记本 CPU 吃满卡死，也方便精准复现资源排队行为。",
                    },
                    {
                        "target": "include_dashboard=False 轻量启动提速",
                        "text": "关闭 Web 监控面板不仅启动更快、省内存，也避免了本地端口（8265）冲突或缺少 dashboard 依赖的警告。",
                    },
                    {
                        "target": "ensure_ray() 幂等封装避免重复 init 报错",
                        "text": "Ray 重复调用 `ray.init()` 默认会报错，先检查 `if not ray.is_initialized():`（或传 `ignore_reinit_error=True`）最稳妥。",
                    },
                ],
                "modify": [
                    {
                        "change": "把本地代码无缝切到公司已有的 Ray 集群",
                        "how": "只需把 `ray.init(...)` 改成 `ray.init(address='auto')`（在集群节点内）或 `ray.init(address='ray://head-ip:10001')`。",
                    },
                    {
                        "change": "脚本跑完后主动释放后台 Ray 进程",
                        "how": "在 `main()` 末尾或 `finally` 块里加上 `ray.shutdown()`，干净回收内存与子进程。",
                    },
                ],
                "limits": "首次导入和启动 Ray 需要拉起本地调度进程与对象存储（约 1～3 秒），不适合总耗时只有几毫秒的微型脚本。",
            },
            "remote-task-square": {
                "title": "给普通函数贴上 @ray.remote：异步派发任务并用 ray.get() 拿回结果",
                "goal": "想把一个耗时的 Python 函数放到独立工作进程里异步跑，但不想折腾 `multiprocessing.Pool` 的繁琐样板？在函数头上加 `@ray.remote`，调用时把 `square(7)` 改成 `square.remote(7)` 就立刻提交到后台并行执行。",
                "result_summary": "远程派发 `square.remote(7)` 后调用 `ray.get(ref)`，成功取回计算结果 `49`。",
                "explain": [
                    {
                        "target": "square.remote(7) 立刻返回一个“取件凭证”（ObjectRef）",
                        "text": "调用 `.remote()` 不会傻等算完，而是毫秒级返回一个 `ObjectRef`（类似 Future/Promise 凭证），后台 Worker 进程同时开始干活。",
                    },
                    {
                        "target": "ray.get(ref) 阻塞等待并取出真实结果",
                        "text": "只有当你真正需要结果时才调 `ray.get()`；如果远程函数里抛了异常，`ray.get()` 会把异常封装成 `RayTaskError` 带回主进程方便排查。",
                    },
                    {
                        "target": "天然绕开 Python 全局解释器锁（GIL）",
                        "text": "每个远程任务跑在独立的工作进程里，纯 Python CPU 密集型计算也能真正吃满多核。",
                    },
                ],
                "modify": [
                    {
                        "change": "给 `ray.get()` 加上超时上限防止远程任务死锁卡死",
                        "how": "传入 `ray.get(ref, timeout=5.0)`，超过 5 秒未算完就会抛出 `GetTimeoutError`。",
                    },
                    {
                        "change": "把上一个任务的凭证直接传给下一个任务（自动形成流水线依赖）",
                        "how": "直接把 `ObjectRef` 作为参数传给下一个 `.remote()` 调用，Ray 会等 `r1` 算完后直接从共享内存喂给 `step2`。",
                    },
                ],
                "limits": "远程函数的入参和返回值都必须能被 `cloudpickle` 序列化（像已打开的文件句柄、数据库连接等不可序列化对象不能直接传进或传出任务）。",
            },
            "parallel-map-tasks": {
                "title": "一行列表推导式并行跑 8 个任务，再一次性 ray.get() 齐收结果",
                "goal": "如果你把 `ray.get(heavy.remote(i))` 写进 `for` 循环里，每派发 1 个就原地干等它算完，就白白变成了串行！正确的“并行 Map”姿势是：先用列表推导式把 8 个任务一口气全派发出去，最后一次性 `ray.get(refs)` 收网。",
                "result_summary": "并发提交 8 个 `heavy.remote(i)` 任务并一次性 `ray.get(refs)`，按原顺序准确收齐 `[1, 2, ..., 8]`。",
                "explain": [
                    {
                        "target": "先全发出去：refs = [heavy.remote(i) for i in range(8)]",
                        "text": "循环里只做非阻塞提交，瞬间把 8 个任务全塞进 Ray 调度队列，所有空闲 CPU 核立刻满载开工。",
                    },
                    {
                        "target": "再统一收网：ray.get(refs)",
                        "text": "`ray.get()` 直接支持传凭证列表，并且保证返回结果的顺序与输入 `refs` 列表一一对应，不会因为谁先算完而乱序。",
                    },
                    {
                        "target": "切忌写成 [ray.get(heavy.remote(i)) for i in range(8)]",
                        "text": "这是 Ray 新手最容易踩的“伪并行”反模式——每次循环都卡在 `get()` 上，8 个任务变成一个个排队串行。",
                    },
                ],
                "modify": [
                    {
                        "change": "当任务有几万个时，按每批 100 个控制并发水位避免内存爆掉",
                        "how": "配合 `ray.wait` 维护一个固定长度的在途队列：每完成 1 个就补交 1 个新任务。",
                    },
                    {
                        "change": "每个任务计算量极小时，把 100 条数据打包成一批传给一个任务",
                        "how": "把 `heavy` 改成接收 `chunk: list[int]`，减少任务调度和序列化开销。",
                    },
                ],
                "limits": "同时真正跑起来的并发数受集群/本机 `num_cpus` 总核数限制（本机设 2 核时最多同时跑 2 个，其余自动排队）；如果单个任务耗时极短（微秒级），调度开销可能高于计算本身。",
            },
            "actor-counter": {
                "title": "用有状态 Actor（@ray.remote class）在后台常驻一个共享计数器",
                "goal": "普通 `@ray.remote` 函数是无状态的，跑完内存就销毁了；如果你想在分布式环境里维护一个常驻内存的状态（比如计数器、已加载进显存的大模型、限流令牌桶），就给 Python 类贴上 `@ray.remote` 变成 Actor！",
                "result_summary": "创建 `Counter` Actor，多次远程调用 `inc` 后读取 `value`，最终准确累加得到 `5`。",
                "explain": [
                    {
                        "target": "Counter.remote() 启动一个常驻工作进程",
                        "text": "实例化 Actor 时，Ray 会为它分配一个专属后台进程并保留 `self.n` 等所有实例属性，只要句柄还在它就一直活着。",
                    },
                    {
                        "target": "Actor 方法调用也必须加 .remote()",
                        "text": "调用 `c.inc.remote(2)` 和 `c.value.remote()` 都会返回 `ObjectRef`，需要用 `ray.get()` 取值；且同一个 Actor 内部的方法调用默认按顺序排队执行，天然无竞态脏写。",
                    },
                    {
                        "target": "AI 推理部署的基石",
                        "text": "把耗时的模型加载写在 `__init__` 里、预测写在 `predict()` 里，起 4 个 Actor 就是一套多进程并行推理池。",
                    },
                ],
                "modify": [
                    {
                        "change": "给 Actor 起个全局名字，让其他脚本也能直接按名字连上来调用",
                        "how": "创建时传 `Counter.options(name='global_counter').remote()`，别处用 `ray.get_actor('global_counter')` 即可获取句柄。",
                    },
                    {
                        "change": "允许单个 Actor 同时处理多个异步 I/O 请求（如调外部 API）",
                        "how": "把 Actor 方法写成 `async def` 并在装饰器传 `@ray.remote(max_concurrency=10)`。",
                    },
                ],
                "limits": "所有对 Actor 的方法调用都必须带上 `.remote()`，不能像普通对象那样直接读写 `c.n` 属性；另外如果没用完就丢掉 Actor 句柄，Ray 会在引用归零后自动回收销毁该 Actor 及其状态。",
            },
            "object-put-get": {
                "title": "用 ray.put() 把大对象一次存进共享内存，供多个任务零拷贝复用",
                "goal": "假设你有一张 500 MB 的特征矩阵要传给 10 个并行任务处理：如果直接 `task.remote(big_data)` 传 10 次，数据会被重复序列化和拷贝 10 遍！先用 `ref = ray.put(big_data)` 一次放进共享内存对象库，再把轻量凭证 `ref` 传给任务，省时又省内存。",
                "result_summary": "将含中文内容的字典 `{'msg': '你好', 'n': 42}` 存入对象存储并通过 `ray.get(ref)` 完整无损读回。",
                "explain": [
                    {
                        "target": "ray.put(payload) 存入 Plasma 共享内存对象库",
                        "text": "把 Python 对象写入本机共享内存并返回极轻量的 `ObjectRef` 凭证；同一节点上的多个 Worker 进程可以直接零拷贝读取 NumPy 数组。",
                    },
                    {
                        "target": "ray.get(ref) 从共享内存读回",
                        "text": "任何持有 `ref` 的任务或主进程都能读回原对象（注意取出来的共享 NumPy 数组默认只读，防止多进程互相写乱）。",
                    },
                    {
                        "target": "什么时候该显式用 ray.put()？",
                        "text": "当同一份较大只读数据（模型权重、大字典、大表）需要被多个远程任务反复共享时，先 `put` 一次再传 `ref` 收益最大。",
                    },
                ],
                "modify": [
                    {
                        "change": "把一份共享配置字典传给 10 个并行任务",
                        "how": "先 `cfg_ref = ray.put(big_cfg)`，再 `[worker.remote(cfg_ref, i) for i in range(10)]`，任务函数形参直接收到解包后的字典。",
                    },
                    {
                        "change": "对只读 NumPy 大数组做零拷贝共享处理",
                        "how": "直接 `arr_ref = ray.put(np.zeros((10000, 1000)))`，传给各 Worker 读取计算几乎不额外占内存。",
                    },
                ],
                "limits": "对于只有几十字节的小字典或整数，显式 `ray.put()` 反而多一次对象库读写，性能收益有限；Ray 本身会自动内联小对象，只有共享较大数据时才值得手动 `put`。",
            },
            "wait-first-ready": {
                "title": "用 ray.wait() 优先捞出“最先算完”的结果，不被慢任务卡住进度",
                "goal": "派发了两个任务：一个 0.05 秒就算完，另一个要跑 1 秒。如果直接 `ray.get(refs)`，你必须死等 1 秒后才能看到快的那个结果！用 `ray.wait(refs, num_returns=1)` 可以谁先跑完立刻先收谁，适合流式展示进度或做“双路竞速”。",
                "result_summary": "同时提交快、慢两个任务，调用 `ray.wait(refs, num_returns=1)` 立刻拿到 `ready` 中的快任务结果 `'fast'`。",
                "explain": [
                    {
                        "target": "ready, not_ready = ray.wait(refs, num_returns=1)",
                        "text": "`ray.wait` 把凭证列表一分为二：`ready` 是已经算完可以直接秒 `get` 的列表，`not_ready` 是还在后台跑着的剩余凭证。",
                    },
                    {
                        "target": "边完成边消费的经典循环模式",
                        "text": "写 `while not_ready: ready, not_ready = ray.wait(not_ready, num_returns=1)`，就能按真实完成顺序逐个处理结果、实时更新进度条。",
                    },
                    {
                        "target": "竞速模式（Speculative Execution）",
                        "text": "同时向两个备用接口发请求，谁先返回就用谁，另一个直接取消，轻松压低长尾延迟。",
                    },
                ],
                "modify": [
                    {
                        "change": "加上超时参数避免无限期干等",
                        "how": "调用 `ready, not_ready = ray.wait(refs, num_returns=1, timeout=0.5)`，超时后哪怕一个没完也会把空 `ready` 返回给你做降级。",
                    },
                    {
                        "change": "拿到最先完成的结果后，顺手把剩下没用的慢任务取消掉",
                        "how": "遍历 `for ref in not_ready: ray.cancel(ref, force=True)` 及时释放算力。",
                    },
                ],
                "limits": "`ray.wait` 只是检查完成状态，并不会自动取消 `not_ready` 里的慢任务；如果不再需要它们，记得显式 `ray.get` 收尾或 `ray.cancel` 释放资源。",
            },
            "cancel-pending-task": {
                "title": "用 ray.cancel(..., force=True) 强行叫停卡住或超时的慢任务",
                "goal": "某个远程任务因为外部接口卡死或者用户点了“停止生成”，需要立刻中止而不是白占 CPU 10 秒钟。用 `ray.cancel(ref, force=True)` 可以直接中止正在运行的远程任务，之后对它调 `ray.get()` 会明确抛出取消异常。",
                "result_summary": "提交耗时 10 秒的 `sleepy` 任务后立即强制取消，验证后续 `ray.get(ref)` 按预期抛出 `TaskCancelledError`。",
                "explain": [
                    {
                        "target": "ray.cancel(ref, force=True) 强制中止正在执行的任务",
                        "text": "`force=False`（默认）只能取消还在队列里没开跑的任务；加了 `force=True` 后，Ray 会向正在运行该任务的 Worker 发送中断信号将其强行终止。",
                    },
                    {
                        "target": "被取消后调用 ray.get() 会抛出 TaskCancelledError",
                        "text": "调用方可以通过 `except ray.exceptions.TaskCancelledError:` 精准区分“任务被主动取消”还是“代码执行报错”。",
                    },
                    {
                        "target": "常与 ray.wait(..., timeout=...) 搭配做任务级超时止损",
                        "text": "在限定时间内没出现在 `ready` 里的慢任务，直接循环 `cancel` 掉，避免僵尸任务拖垮整个节点。",
                    },
                ],
                "modify": [
                    {
                        "change": "递归连带取消该任务内部派生出来的所有子任务",
                        "how": "加上参数 `recursive=True`（默认即为 `True`），防止父任务停了子任务还在后台偷跑。",
                    },
                    {
                        "change": "在取消前给任务留一点软清理机会（不直接杀进程）",
                        "how": "对于普通纯 Python 循环，先设 `force=False` 测试排队取消，或结合外部停止标志优雅退出。",
                    },
                ],
                "limits": "对已经跑完的任务调用 `ray.cancel` 不会生效也不会回滚结果；且 `force=True` 会强行中断甚至杀掉执行中的 Worker 进程，若任务正在写本地文件可能会留下半截脏文件。",
            },
            "task-num-cpus-hint": {
                "title": "给轻量任务声明小数 CPU（num_cpus=0.5），让 2 核机器一次并发跑 4 个",
                "goal": "Ray 默认假设每个 `@ray.remote` 任务要独占 1 整颗 CPU 核——如果任务大部分时间在等网络响应（I/O 密集型），2 核机器一次只能跑 2 个，CPU 闲得发慌！声明 `@ray.remote(num_cpus=0.5)`，就能在同一台 2 核机器上同时并发跑 4 个轻量任务。",
                "result_summary": "将 `light` 任务声明为 `num_cpus=0.5` 并并发执行 4 个任务，成功准确收齐 4 项计算结果。",
                "explain": [
                    {
                        "target": "@ray.remote(num_cpus=0.5) 小数资源配额",
                        "text": "Ray 的资源调度器支持小数核（甚至 `num_gpus=0.25` 让 4 个小模型共享 1 张显卡！），本质是按逻辑配额控制最大并发槽位数。",
                    },
                    {
                        "target": "注意：这是“逻辑调度配额”，不是硬性 CPU 限速器",
                        "text": "声明 `0.5` 只是告诉调度器“每颗核上允许同时塞 2 个这种任务”，操作系统本身仍会自由调度实际算力，因此最适合 I/O 密集或轻量任务。",
                    },
                    {
                        "target": "也可以在每次调用时动态覆写资源需求",
                        "text": "不需要写两个函数，用 `light.options(num_cpus=1).remote(x)` 就能临时给某次重计算多分配核数。",
                    },
                ],
                "modify": [
                    {
                        "change": "声明需要 GPU 显卡的推理任务",
                        "how": "写成 `@ray.remote(num_gpus=1)`（或者小模型共用一张卡写 `num_gpus=0.5`），Ray 会自动注入对应的 `CUDA_VISIBLE_DEVICES`。",
                    },
                    {
                        "change": "给吃内存的任务设置最小内存预留防止 OOM",
                        "how": "加上 `memory=512 * 1024 * 1024`（单位字节），调度器会挑剩余内存充足的节点派发。",
                    },
                ],
                "limits": "如果声明的资源超过了整个集群单个节点的最大上限（比如在 2 核本机声明 `num_cpus=4`），任务会一直处于等待资源的排队挂起状态而永远跑不起来。",
            },
        },
    },
    "api-serving/sse-starlette": {
        "taxonomy": [
            {
                "id": "basic",
                "name": "基础流式推送（打字机效果核心）",
                "description": "用 `EventSourceResponse` 把服务端内容源源不断推给浏览器：从最简单的中文问候流，到大模型逐 Token 吐字与 JSON 数据包推送。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["hello", "最简中文问候流"],
                    ["tokens", "逐 Token 与 JSON 流"],
                ],
            },
            {
                "id": "control",
                "name": "多事件分流与心跳保活（Ping）",
                "description": "在同一条连接上用不同事件名区分“进度”和“最终结果”，并开启定时 `ping` 防止长连接被 Nginx 或代理网关悄悄掐断。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["ping", "心跳保活（Ping）"],
                    ["named", "具名事件分流"],
                ],
            },
            {
                "id": "lifecycle",
                "name": "流式传输中途报错处理",
                "description": "HTTP 200 响应头已经发出去了，半路大模型报错怎么办？学会在流里推送专属 `error` 事件体面通知前端。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["error", "中途推送错误事件"],
                ],
            },
            {
                "id": "client",
                "name": "真实客户端流式消费（uvicorn + httpx）",
                "description": "起一个真实本地服务并用 `httpx.stream` 逐行读取 SSE 帧，还原线上真实的端到端流式消费链路。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["httpx", "httpx 实时逐行读取"],
                ],
            },
            {
                "id": "common",
                "name": "看懂 SSE 协议文本编码格式",
                "description": "亲手调用 `ServerSentEvent.encode()`，一眼看透浏览器 `EventSource` 收到的底层纯文本到底长什么样。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["encode", "SSE 帧编码细节"],
                ],
            },
        ],
        "cases": {
            "hello-event-stream": {
                "title": "10 行搭一个 SSE 流式接口，把中文问候逐条推给前端",
                "goal": "像 ChatGPT 那种一个字一个字往外蹦的“打字机效果”，背后的标准 HTTP 协议就是 **SSE（Server-Sent Events）**。在 Starlette/FastAPI 里把一个 `async def` 异步生成器包进 `EventSourceResponse`，就能单向持续往浏览器推数据。",
                "result_summary": "通过 `TestClient` 请求 SSE 路由，返回 `text/event-stream` 响应且流内容包含完整中文问候「你好」。",
                "explain": [
                    {
                        "target": "EventSourceResponse(async_generator())",
                        "text": "它会自动把响应头设成 `Content-Type: text/event-stream`、`Cache-Control: no-cache`，并每当你 `yield` 一条事件就立刻刷出到网络。",
                    },
                    {
                        "target": "为什么 AI 对话优先选 SSE 而不是 WebSocket？",
                        "text": "大模型回答本质是“用户发一次请求，服务端单向持续吐字”：SSE 就是普通 HTTP，天然兼容鉴权头、CDN、负载均衡和浏览器断线自动重连，比 WebSocket 简单太多。",
                    },
                    {
                        "target": "yield ServerSentEvent(data=...)",
                        "text": "每 `yield` 一次就向客户端推送一帧完整消息，支持直接传中文 UTF-8 字符串。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 FastAPI 路由里直接返回 SSE 流",
                        "how": "FastAPI 底层就是 Starlette，直接在 `@app.get('/stream') async def stream(): return EventSourceResponse(gen())` 里用即可，零适配成本。",
                    },
                    {
                        "change": "在循环里检查用户是否已经关闭浏览器，及时停止烧大模型 Token",
                        "how": "在 `async for` 里判断 `if await request.is_disconnected(): break`，用户关掉页面立刻停掉后台生成。",
                    },
                ],
                "limits": "单元测试用的 `TestClient` 会一次性把整条流消费完再返回字符串，看不到实时逐帧到达的时间间隔；要测真实逐行流式到达请看 `httpx-stream-consume` 案例。",
            },
            "token-chunk-stream": {
                "title": "大模型打字机实战：用 event=token 逐字推送，最后发 event=done 收尾",
                "goal": "给 AI 聊天接口做流式输出时，前端不仅要收一个个文字碎片，还得明确知道“什么时候全部说完了”好把停止按钮变回发送按钮。用 `event='token'` 逐字推送正文，结束后发一条 `event='done'` 收尾信号，前后端协议清清楚楚。",
                "result_summary": "按顺序推送 `['流', '式', '输', '出']` 四个 `event: token` 帧并追加 `event: done` 结束帧，响应体完整命中所有字段。",
                "explain": [
                    {
                        "target": "ServerSentEvent(data=tok, event='token')",
                        "text": "显式指定 `event='token'` 后，前端可以用 `es.addEventListener('token', ...)` 专门把每个字拼到对话框末尾。",
                    },
                    {
                        "target": "流末尾显式发一条 event='done' 结束信号",
                        "text": "如果没有结束信号，浏览器 `EventSource` 在服务端正常关闭连接后可能会误以为“断网了”而自动重新发起请求！收到 `done` 后前端主动 `es.close()` 最稳妥。",
                    },
                    {
                        "target": "无缝对接 OpenAI / Anthropic 的 stream=True",
                        "text": "把示例里的 `TOKENS` 列表换成 `async for chunk in openai_stream:` 就能直接上线真实 AI 对话接口。",
                    },
                ],
                "modify": [
                    {
                        "change": "按 OpenAI 官方 SSE 惯例，用 `[DONE]` 哨兵文本收尾",
                        "how": "循环结束后 `yield ServerSentEvent(data='[DONE]')`，方便直接复用现成的 OpenAI 前端 SDK 解析器。",
                    },
                    {
                        "change": "加上 `id=str(idx)` 序号，方便前端断线重连时从断点续传",
                        "how": "写成 `yield ServerSentEvent(data=tok, event='token', id=str(i))`，浏览器重连时会自动在请求头带上 `Last-Event-ID`。",
                    },
                ],
                "limits": "本案例仅演示协议层的逐帧推送；真实部署在 Nginx 后面时，务必在响应头或 Nginx 配置里关闭缓冲（`X-Accel-Buffering: no`），否则 Nginx 会把所有字攒完一次性吐出来，打字机效果全无。",
            },
            "json-data-events": {
                "title": "在 SSE 的 data 字段里塞 JSON 对象，同时传递文字片段、序号与元数据",
                "goal": "纯字符串 `data: 你好` 很难同时携带“文字内容 + 是否思考过程 + 引用来源编号”等多维度信息。把字典用 `json.dumps(..., ensure_ascii=False)` 序列化后放进 `data`，前端每收到一帧 `JSON.parse(e.data)` 就能拿到结构化增量包。",
                "result_summary": "将含中文和业务字段的字典序列化为 JSON 推入 SSE `data:` 行，验证响应包含完整 JSON 结构。",
                "explain": [
                    {
                        "target": "json.dumps(payload, ensure_ascii=False)",
                        "text": "SSE 的 `data` 字段只接受字符串；加上 `ensure_ascii=False` 让中文直接以 UTF-8 原样传输，既节省带宽，抓包调试时也一眼能看懂中文而不是一堆 `\\u4f60\\u597d`。",
                    },
                    {
                        "target": "单行 JSON 天然规避 SSE 多行换行拆包问题",
                        "text": "SSE 协议规定空行代表一帧结束，而 `json.dumps` 默认输出紧凑单行字符串（内部的换行会转义成 `\\n`），绝不会意外把一帧劈成两半。",
                    },
                    {
                        "target": "前后端扩展字段零破坏",
                        "text": "以后想在每帧里顺手多塞一个 `latency_ms` 或 `citation_id`，只往字典里加个键即可，老前端照常解析不报错。",
                    },
                ],
                "modify": [
                    {
                        "change": "推送 Pydantic 模型对象作为 SSE JSON 载荷",
                        "how": "直接调用 `ServerSentEvent(data=chunk_model.model_dump_json(), event='delta')`，省去手写 `json.dumps`。",
                    },
                    {
                        "change": "用 `type` 字段在同一个默认通道里区分思考、正文、引用与统计",
                        "how": "推送 `{'type': 'thinking', 'delta': '...'}`、`{'type': 'text', 'delta': '...'}`、`{'type': 'usage', 'tokens': 120}`。",
                    },
                ],
                "limits": "如果不传 `ensure_ascii=False`，中文会被转义成 `\\uXXXX` 拉长传输体积；另外不要在单帧 JSON 里塞几 MB 的大二进制 Base64，以免阻塞流式解析。",
            },
            "named-events": {
                "title": "同一条 SSE 连接分多路频道：用 progress 和 result 具名事件分别处理",
                "goal": "跑一个耗时的文档分析或 Agent 任务时，既想在顶部实时更新进度条（`20% → 80%`），又想在最后把完整结果渲染到正文区。给不同消息打上 `event='progress'` 和 `event='result'` 标签，前端按事件名分频道监听，逻辑清清爽爽！",
                "result_summary": "同一条 SSE 响应流里依次推送 `event: progress` 与 `event: result`，验证响应文本同时包含两类具名事件。",
                "explain": [
                    {
                        "target": "event: progress 与 event: result 分频道路由",
                        "text": "浏览器的 `EventSource` 支持 `es.addEventListener('progress', updateBar)` 和 `es.addEventListener('result', renderCard)`，不用把所有逻辑全堆在 `onmessage` 的 `if/else` 里。",
                    },
                    {
                        "target": "不指定 event 时默认属于 'message' 频道",
                        "text": "只有省略 `event=` 参数的消息才会触发前端的 `es.onmessage` 回调；一旦写了具名 `event`，前端必须用对应的 `addEventListener` 才能收到！",
                    },
                    {
                        "target": "特别适合多步 AI Agent 展示“正在搜索 → 正在总结 → 最终答案”",
                        "text": "每切换一个工具步骤推一条 `progress` 事件，用户全程知道 AI 没卡死。",
                    },
                ],
                "modify": [
                    {
                        "change": "给前端增加 `tool_start` 和 `tool_end` 事件实时显示工具调用折叠卡片",
                        "how": "在 Agent 调工具前后分别 `yield ServerSentEvent(event='tool_start', data=json.dumps({'tool': name}))`。",
                    },
                    {
                        "change": "如果前端用 `fetch` 而不是 `EventSource` 消费 POST SSE 流",
                        "how": "配合 `@microsoft/fetch-event-source` 库，它同样原生支持按 `event` 字段分发处理。",
                    },
                ],
                "limits": "新手高频踩坑：一旦服务端设置了自定义 `event='progress'`，浏览器里只监听 `es.onmessage` 是**收不到**这条消息的，必须改用 `es.addEventListener('progress', ...)`。",
            },
            "ping-keepalive": {
                "title": "开启 ping 心跳保活：防止 AI 思考太久，长连接被网关/浏览器悄悄掐断",
                "goal": "推理模型（如 R1/o1）或者复杂 RAG 检索动不动要思考 30 秒才吐第一个字——在这期间如果连接上一字节数据都不发，Nginx、云负载均衡或浏览器往往会在 30～60 秒直接把空闲连接掐断！给 `EventSourceResponse` 配上 `ping=` 参数，就能定时自动发空注释心跳保命。",
                "result_summary": "配置 `EventSourceResponse(..., ping=...)` 维持长连接并成功读回完整业务载荷。",
                "explain": [
                    {
                        "target": "EventSourceResponse(gen(), ping=15)",
                        "text": "每隔指定秒数（生产常用 15～20 秒），如果业务生成器还没吐新数据，`sse-starlette` 会自动向客户端发一条 SSE 注释帧（以冒号 `:` 开头）刷新连接活跃计时器。",
                    },
                    {
                        "target": "心跳帧对前端业务代码完全透明",
                        "text": "按 SSE 规范，以冒号开头的行属于注释（Comment），浏览器 `EventSource` 收到后会自动忽略，绝不会污染你的聊天文字。",
                    },
                    {
                        "target": "帮你顺便尽早感知死连接",
                        "text": "发送心跳帧时如果发现底层 TCP 已经断开，服务端也能更早察觉并回收协程资源。",
                    },
                ],
                "modify": [
                    {
                        "change": "自定义心跳注释内容（方便抓包排查）",
                        "how": "在 `EventSourceResponse` 中传入 `ping_message_factory=lambda: ServerSentEvent(comment='keepalive')`。",
                    },
                    {
                        "change": "线上推荐把 `ping` 设在 15 秒左右",
                        "how": "大多数云负载均衡（ALB/Nginx）默认空闲超时为 60 秒，`ping=15` 既稳稳保活又几乎不占带宽。",
                    },
                ],
                "limits": "不同版本 `sse-starlette` 发出的默认 ping 注释帧文本格式略有差异，前端或测试代码切勿对 ping 注释字面量做硬编码断言。",
            },
            "error-event-midstream": {
                "title": "流式输出半路报错怎么办？推送专属 event: error 优雅通知前端",
                "goal": "普通接口报错可以返回 HTTP 500，但 SSE 流一旦开始吐第一个字，HTTP 200 状态码就已经发出去了，再也没法改回 500！正确做法是在生成器里捕获异常，推送一条 `event='error'` 的结构化事件再结束流，让前端弹出友好提示而不是莫名断流。",
                "result_summary": "在流式响应中依次推送 `token` → `event: error` → `token`，验证响应流完整包含 `event: error` 帧。",
                "explain": [
                    {
                        "target": "为什么不能让生成器直接抛未捕获异常？",
                        "text": "HTTP 200 头已发出去，半路抛异常只会导致 TCP 连接被粗暴掐断；前端根本分不清是“用户自己断网了”还是“后端大模型额度用光了”。",
                    },
                    {
                        "target": "try ... except Exception: yield ServerSentEvent(event='error', data=...)",
                        "text": "把错误码和人话原因打包成 JSON 走 `event='error'` 推下去，前端监听到后既能展示「服务繁忙，请重试」，又能避免触发无意义的自动重连。",
                    },
                    {
                        "target": "可区分“可恢复告警”与“致命终止”",
                        "text": "像案例里那样推完 `error` 后仍可选择继续推降级内容，或者直接 `return` 干净收尾。",
                    },
                ],
                "modify": [
                    {
                        "change": "用标准结构化 JSON 返回错误码和是否允许重试",
                        "how": "写 `yield ServerSentEvent(event='error', data=json.dumps({'code': 'RATE_LIMIT', 'message': '请求过快，请稍后再试', 'retryable': True}, ensure_ascii=False))`。",
                    },
                    {
                        "change": "遇到不可恢复错误时，推完 `error` 帧后立刻 `return` 结束流",
                        "how": "在 `except` 块里 `yield` 完错误事件紧跟 `return`，防止后续代码继续往坏掉的状态里写数据。",
                    },
                ],
                "limits": "SSE 协议本身没有规定 `event: error` 的载荷格式（而且浏览器 `EventSource` 原生的 `onerror` 回调也会在断网时触发），客户端必须自行约定并解析自定义的业务 `error` 事件。",
            },
            "httpx-stream-consume": {
                "title": "真实端到端流式消费：uvicorn 起服务 + httpx.stream() 逐行读 SSE",
                "goal": "用 `TestClient` 测 SSE 总感觉隔了一层——真实客户端到底是怎么一边收一边解析 `data:` 行的？本案例在后台线程用 `uvicorn` 拉起真 HTTP 服务，前台用 `httpx.stream('GET', ...)` 逐行实时消费，还原最真实的生产对接链路。",
                "result_summary": "在后台线程启动真实 SSE 服务并用 `httpx.stream` 逐行消费，成功收到并断言包含 `data:` 业务行。",
                "explain": [
                    {
                        "target": "with httpx.stream('GET', url) as resp: for line in resp.iter_lines():",
                        "text": "如果用普通的 `httpx.get(url)`，客户端会傻等整个流彻底关闭才返回；必须用 `httpx.stream()` + `iter_lines()` 才能每到一行立刻吐出来。",
                    },
                    {
                        "target": "uvicorn 后台线程 + 真实 TCP 端口验证",
                        "text": "走过完整的 HTTP 协议栈和分块传输（Chunked Transfer），验证了端到端的真实流式行为而非内存假模拟。",
                    },
                    {
                        "target": "手动解析 `data:` 行只需 3 行代码",
                        "text": "遇到 `line.startswith('data:')` 时截取 `line[5:].strip()` 就能拿到载荷，连第三方 SSE 客户端库都不用装。",
                    },
                ],
                "modify": [
                    {
                        "change": "自动申请操作系统随机空闲端口，彻底避免 8765 端口冲突",
                        "how": "先用 `socket` 绑定 `('127.0.0.1', 0)` 拿到一个 garantiert 空闲端口号再传给 `uvicorn.Config`。",
                    },
                    {
                        "change": "如果要解析带 `event:`、`id:` 和多行 `data:` 的完整 SSE 客户端",
                        "how": "搭配轻量库 `httpx-sse`（`connect_sse(client, 'GET', url)`），直接产出结构化 `ServerSentEvent` 对象。",
                    },
                ],
                "limits": "示例使用本地端口通信（若端口被本机其他进程占用需更换空闲端口）；另外消费长流时记得把 `httpx` 的读取超时适当放宽（如 `timeout=httpx.Timeout(None, connect=5.0)`）。",
            },
            "server-sent-event-encode": {
                "title": "透视 SSE 协议真相：用 ServerSentEvent.encode() 看清底层纯文本帧",
                "goal": "SSE 听起来高大上，其实协议简单到令人发指——它就是几行 `键: 值` 拼起来的纯文本，最后用两个换行结束一帧！调用 `ServerSentEvent.encode()` 把 `data`、`event`、`id`、`retry` 编码出来，一眼看懂全协议规范。",
                "result_summary": "对包含多行 `data='hello\\nworld'`、`event='msg'`、`id='7'`、`retry=3000` 的事件调用 `encode()`，验证正确生成多行 `data:` 与全部控制字段。",
                "explain": [
                    {
                        "target": "多行 data 会自动拆成多条 data: 行",
                        "text": "`'hello\\nworld'` 编码后会变成 `data: hello` 和 `data: world` 两行，客户端收到后会自动用 `\\n` 拼还原，绝不会破坏协议格式。",
                    },
                    {
                        "target": "id 与 retry 的实战含义",
                        "text": "`id: 7` 让浏览器记住最后收到的消息号以便断线续传；`retry: 3000` 告诉浏览器“万一断线，请等 3000 毫秒（3 秒）后再重连”，单位是**毫秒**！",
                    },
                    {
                        "target": "帧末尾的双换行（\\r\\n\\r\\n 或 \\n\\n）是消息边界",
                        "text": "浏览器就是靠检测到连续两个换行符，才知道这一条事件已经收齐、可以触发回调了。",
                    },
                ],
                "modify": [
                    {
                        "change": "自定义行分隔符为标准 Unix 换行 `\\n`",
                        "how": "构造时传入 `ServerSentEvent(data='hi', sep='\\n')`，方便与某些只认 `\\n` 的简易客户端对接。",
                    },
                    {
                        "change": "手写一个极简纯文本注释心跳帧",
                        "how": "调用 `ServerSentEvent(comment='ping').encode()`，生成的就是标准的 `: ping\\r\\n\\r\\n`。",
                    },
                ],
                "limits": "`retry` 字段的单位是**毫秒**而不是秒（传 `3` 会让浏览器每 3 毫秒疯狂重连一次，务必传 `3000`）；且不同版本 `encode()` 返回值可能是 `bytes` 或 `str`，使用时注意做类型兼容。",
            },
        },
    },
    "api-serving/uvicorn": {
        "taxonomy": [
            {
                "id": "start",
                "name": "在 Python 代码里启动 ASGI 服务",
                "description": "不敲命令行，直接在脚本或测试线程里用 `Config` + `Server` 拉起 ASGI 应用，以及用工厂函数延迟创建应用。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["programmatic", "Config + Server 编程式启动"],
                    ["factory", "工厂模式延迟建 App"],
                ],
            },
            {
                "id": "process",
                "name": "避坑指南：多进程（workers）与热重载（reload）",
                "description": "搞清为什么 `workers` 和 `reload` 在代码里调 `Server.run()` 不生效，学会正确的生产/开发命令行用法。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["workers", "多进程 workers 边界"],
                    ["reload", "开发热重载 reload 边界"],
                ],
            },
            {
                "id": "lifecycle",
                "name": "应用生命周期（lifespan）与优雅停机",
                "description": "在服务启动时加载资源、退出时清理连接（`lifespan`），并演示如何等正在处理的请求全跑完再优雅关停（`should_exit`）。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["lifespan", "启动/关闭钩子（lifespan）"],
                    ["shutdown", "等在途请求跑完再停机"],
                ],
            },
            {
                "id": "ops",
                "name": "自定义日志格式与本地 HTTPS 自签证书",
                "description": "把自定义 `dictConfig` 日志配置交给 Uvicorn 统一格式，以及在本地用临时自签证书验证 HTTPS 启动参数。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["logging", "自定义日志配置"],
                    ["tls", "本地 HTTPS / 自签证书"],
                ],
            },
        ],
        "cases": {
            "run-asgi-programmatic": {
                "title": "在 Python 线程里编程式拉起 Uvicorn 服务，测完即关不留僵尸进程",
                "goal": "写端到端集成测试或桌面小工具内嵌本地 API 时，不想手动去终端敲 `uvicorn app:app` 再按 Ctrl+C。用 `uvicorn.Config` + `uvicorn.Server` 在子线程拉起服务、用 `httpx` 打通请求、再设 `server.should_exit = True` 干净收尾。",
                "result_summary": "在临时随机端口启动 Starlette 应用，`httpx` 请求返回 `ok` 后通过 `should_exit` 优雅关闭，服务线程干净退出。",
                "explain": [
                    {
                        "target": "uvicorn.Config(app, host='127.0.0.1', port=port) + uvicorn.Server(cfg)",
                        "text": "相比高层封装的 `uvicorn.run()`，`Server` 实例把生命周期控制权交给了你：随时可以检查 `server.started` 确认端口已监听，随时通过 `server.should_exit = True` 触发停机。",
                    },
                    {
                        "target": "在子线程里运行记得覆盖 install_signal_handlers",
                        "text": "Python 只允许主线程注册操作系统信号（SIGINT/SIGTERM），把 `Server` 放子线程跑时通常不需要（或覆盖为空）信号监听，避免报线程信号错。",
                    },
                    {
                        "target": "绑定 127.0.0.1 随机空闲端口，CI 并发测试零冲突",
                        "text": "先向系统要一个空闲端口再传给 `Config`，哪怕 10 个测试并行跑也绝不会撞端口。",
                    },
                ],
                "modify": [
                    {
                        "change": "在异步代码（如已有事件循环的测试）里直接 `await server.serve()`",
                        "how": "不用开新线程，直接 `task = asyncio.create_task(server.serve())`，测完后设 `server.should_exit = True; await task`。",
                    },
                    {
                        "change": "调低测试时的日志噪音，不让终端刷满访问日志",
                        "how": "在 `uvicorn.Config(...)` 里加上 `log_level='warning', access_log=False`。",
                    },
                ],
                "limits": "脚本内嵌线程启动非常适合自动化集成测试和本地桌面工具；正式生产环境部署应使用命令行 `uvicorn` 配合 `systemd` / Docker / Kubernetes 等进程管理器。",
            },
            "factory-app-string": {
                "title": "用 factory=True 工厂模式延迟创建 App，按不同环境变量组装不同实例",
                "goal": "如果应用一被 `import` 就立刻连接数据库、加载大模型，写单元测试或切换开发/生产配置时会非常痛苦。把建 App 的逻辑包进 `def create_app():` 函数，配 `factory=True` 让 Uvicorn 在真正启动时才调用它创建应用。",
                "result_summary": "以 `Config(create_app, factory=True)` 启动服务，请求接口成功返回 `{'factory': True}`。",
                "explain": [
                    {
                        "target": "什么是应用工厂模式（App Factory）？",
                        "text": "不再在模块顶层直接写 `app = FastAPI()`，而是写一个返回应用实例的函数 `create_app()`；测试时可以轻松传假配置，生产多进程启动时每个 Worker 各自独立初始化连接池。",
                    },
                    {
                        "target": "Config(create_app, factory=True) 或 CLI --factory",
                        "text": "编程式启动直接传函数对象并设 `factory=True`；命令行启动则写 `uvicorn myapp.main:create_app --factory`。",
                    },
                    {
                        "target": "多进程 workers 下的必杀优势",
                        "text": "开启 `--workers 4` 时，用工厂模式能确保 4 个子进程各自在 fork 之后才新建数据库连接，避免共享父进程套接字导致连接错乱。",
                    },
                ],
                "modify": [
                    {
                        "change": "用命令行启动模块里的工厂函数",
                        "how": "终端运行 `uvicorn pkg.app:create_app --factory --host 0.0.0.0 --port 8000`。",
                    },
                    {
                        "change": "在工厂函数内部读取环境变量决定是否挂载调试路由",
                        "how": "在 `create_app()` 里判断 `if os.getenv('ENV') == 'dev': routes.append(debug_route)`。",
                    },
                ],
                "limits": "工厂函数必须无参可调用（或所有参数都有默认值），且返回值必须是合法的 ASGI 可调用对象（如 FastAPI/Starlette 实例）。",
            },
            "workers-multiprocess-note": {
                "title": "避坑：为什么 Config(workers=2) + Server.run() 其实还是单进程？",
                "goal": "很多开发者在 Python 脚本里写 `uvicorn.Config(app, workers=4)` 再调 `Server(cfg).run()`，以为已经开了 4 个进程扛并发，结果线上一直只吃 1 颗 CPU 核！本案例把 `Config.workers` 的真相讲透，并给出正确的多进程启动姿势。",
                "result_summary": "打印 `Config.workers` 配置并对照说明 `Server.run()` 单进程边界与推荐的 CLI 多进程启动命令。",
                "explain": [
                    {
                        "target": "Server.run() 只负责跑当前这 1 个进程",
                        "text": "`uvicorn.Server` 本身不包含多进程管理器；多进程（`Multiprocess` 监督器）是由顶层 `uvicorn.run('mod:app', workers=4)` 或命令行 `uvicorn mod:app --workers 4` 拉起的。",
                    },
                    {
                        "target": "多进程必须传“导入字符串”（'module:app'）而不能传内存里的 app 对象",
                        "text": "子进程是全新拉起的 Python 解释器，没法直接接收内存里的函数对象，必须靠 `'myapp:app'` 字符串各自重新导入一遍。",
                    },
                    {
                        "target": "线上常见搭配：Gunicorn + UvicornWorker 或直接 uvicorn --workers",
                        "text": "在 Linux 生产环境，常用 `uvicorn app:app --workers 4`（或容器 K8s 里每 Pod 跑 1 个单进程 Uvicorn 靠多副本水平扩展）。",
                    },
                ],
                "modify": [
                    {
                        "change": "用命令行正确拉起 4 个并发 Worker 进程",
                        "how": "终端执行 `uvicorn myapp.main:app --host 0.0.0.0 --port 8000 --workers 4`。",
                    },
                    {
                        "change": "在 Python 脚本入口（`if __name__ == '__main__':`）里正确启动多进程",
                        "how": "调用 `uvicorn.run('myapp.main:app', workers=4)`（注意第一个参数必须是字符串而不是变量 `app`）。",
                    },
                ],
                "limits": "Windows 与 Unix（macOS/Linux）上的多进程拉起机制（`spawn` vs `fork`）存在差异，本案例刻意不实际 fork 子进程，只做配置与边界说明。",
            },
            "reload-dev-note": {
                "title": "避坑：热重载（reload=True）只适合本地开发 CLI，生产绝对别开！",
                "goal": "开发改完一行代码保存、服务自动重启非常爽，但不少人顺手把 `reload=True` 写进了 `Server.run()` 里发现根本不生效，或者不小心带到生产环境拖垮性能。本案例讲清 `reload` 与 `reload_dirs` 的正确边界。",
                "result_summary": "展示 `Config` 的 `reload` / `reload_dirs` 配置字段，说明 `Server.run()` 不含文件监听监督器并给出推荐开发 CLI 命令。",
                "explain": [
                    {
                        "target": "与 workers 一样，reload 靠外层监督进程工作",
                        "text": "`Server.run()` 只跑服务本身，不会盯文件改动；热重载必须通过 CLI（`uvicorn app:app --reload`）或 `uvicorn.run('app:app', reload=True)` 启用 `ChangeReload` 监督器。",
                    },
                    {
                        "target": "为什么生产环境严禁开启 reload？",
                        "text": "热重载会额外起一个文件监控父进程持续扫描目录变化，既多占内存和 CPU，又无法与 `--workers` 多进程共存，还可能因为写临时日志触发意外重启！",
                    },
                    {
                        "target": "用 reload_dirs 缩小监控范围，防止无限重启循环",
                        "text": "如果项目里有个 `data/` 或 `logs/` 文件夹会不断写入文件，指定 `--reload-dir src` 只盯源码目录，就不会每次跑接口自己把自己重启了。",
                    },
                ],
                "modify": [
                    {
                        "change": "本地开发时只监听 `src/` 目录的 `.py` 改动",
                        "how": "终端运行 `uvicorn src.main:app --reload --reload-dir src`。",
                    },
                    {
                        "change": "排除某些特定目录或文件后缀不触发重载",
                        "how": "加上 `--reload-exclude '*.log' --reload-exclude 'fixtures/*'`。",
                    },
                ],
                "limits": "生产部署务必彻底禁用 `reload`；本案例仅检查 `Config` 字段与规范说明，不实际拉起热重载监督子进程。",
            },
            "lifespan-with-asgi": {
                "title": "用 ASGI lifespan 在服务启动时加载资源、退出时自动清理连接",
                "goal": "数据库连接池、HTTP 客户端或本地 AI 模型不能每次来请求都现建现关，也不能写死在模块导入时。用 `@asynccontextmanager async def lifespan(app):` 在 `yield` 前初始化挂载到 `app.state`，在 `yield` 后优雅释放，Uvicorn 会严格按顺序触发！",
                "result_summary": "服务启动后请求接口验证 `startup` 已执行且 `app.state` 可用；通过 `should_exit` 退出后验证 `events` 中完整记录了 `shutdown`。",
                "explain": [
                    {
                        "target": "yield 之前是 startup，yield 之后是 shutdown",
                        "text": "Uvicorn 在开始接客（接收第一个 HTTP 请求）之前会先跑完 `yield` 前的代码；收到退出信号处理完请求后，会执行 `yield` 后的清理代码。",
                    },
                    {
                        "target": "把共享资源挂在 app.state 上供所有路由读取",
                        "text": "比如 `app.state.db_pool = ...`，各个接口通过 `request.app.state.db_pool` 直接复用同一个连接池，既干净又免去全局变量的测试污染。",
                    },
                    {
                        "target": "用 try ... finally 包住 yield 更稳妥",
                        "text": "即使运行期间出现意外错误，`finally` 里的关闭连接、刷盘日志代码也保证被执行。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 FastAPI 里接入同样的 lifespan 管理 httpx.AsyncClient",
                        "how": "在 `lifespan` 中 `async with httpx.AsyncClient() as client: app.state.http = client; yield`，连手动 close 都省了。",
                    },
                    {
                        "change": "在测试中使用 `with TestClient(app) as client:` 触发 lifespan",
                        "how": "记住 `TestClient(app)` 必须用 `with` 上下文打开才会触发 `startup` 和 `shutdown`，直接 `client = TestClient(app)` 不会跑 lifespan。",
                    },
                ],
                "limits": "如果把 Uvicorn 塞进 `daemon=True` 守护线程里并且主进程直接硬退出，进程被强杀时可能来不及跑完 `shutdown` 清理代码；正确做法是先设 `should_exit = True` 再 `thread.join()` 等待退出。",
            },
            "graceful-shutdown-pattern": {
                "title": "优雅停机实战：收到退出信号时，等正在跑的请求全部答完再关停服务",
                "goal": "线上发版重启服务时，如果直接 `kill -9` 暴力杀进程，正在处理中的用户请求（比如刚生成到一半的大模型回复或支付回调）会瞬间报错断线！本案例模拟一个耗时请求正在跑的过程中触发 `should_exit`，验证 Uvicorn 会先耐心等它答完再干净退出。",
                "result_summary": "在耗时请求处理中途设置 `server.should_exit = True`，验证在途请求完整返回（`finished >= 1`）后服务线程才安全退出。",
                "explain": [
                    {
                        "target": "should_exit = True 相当于收到温和的 SIGTERM / Ctrl+C",
                        "text": "Uvicorn 立刻停止接收新的外部连接，但会放行已经在处理中的在途请求（In-flight Requests）把响应完整发回客户端，再触发 `lifespan` 停机并退出。",
                    },
                    {
                        "target": "STATE['inflight'] 与 STATE['finished'] 追踪在途水位",
                        "text": "案例用计数器精准验证：发出停机指令时确实有请求正在跑，而且退出后该请求确凿完成了而不是被腰斩。",
                    },
                    {
                        "target": "配合 timeout_graceful_shutdown 设最长宽限期",
                        "text": "防止某个死锁长连接拖着服务永远退不出去，Uvicorn 支持设定宽限秒数（如 30 秒），超时再强制关闭。",
                    },
                ],
                "modify": [
                    {
                        "change": "在命令行或 Config 里设置 30 秒优雅停机宽限期",
                        "how": "在 `uvicorn.Config(..., timeout_graceful_shutdown=30)` 或 CLI 加 `--timeout-graceful-shutdown 30`。",
                    },
                    {
                        "change": "对接 Kubernetes 零停机滚动发布",
                        "how": "容器收到 `SIGTERM` 时 Uvicorn 自动进入优雅停机；搭配 K8s 的 `preStop` 钩子稍等 2 秒让负载均衡摘掉流量，即可实现用户零感知发版。",
                    },
                ],
                "limits": "极端情况下如果存在无限期不结束的 SSE/WebSocket 长连接且未设置宽限超时，服务可能会卡住退出，或在达到 `timeout_graceful_shutdown` 后被强制截断；长连接接口应主动监听停机标志尽早收尾。",
            },
            "custom-logging-config": {
                "title": "把自定义 logging dictConfig 交给 Uvicorn，统一项目和框架的日志格式",
                "goal": "默认情况下，Uvicorn 自己打的访问日志和你业务代码用 `logging` 打的日志格式各玩各的，排查线上问题时时间戳都对不齐！把标准 Python `dictConfig` 字典传给 `uvicorn.Config(..., log_config=...)`，就能让整个服务的日志长得整齐划一。",
                "result_summary": "将自定义 `LOGGING_CONFIG` 传入 `uvicorn.Config`，服务正常响应请求并按自定义格式输出 logger 记录。",
                "explain": [
                    {
                        "target": "uvicorn.Config(..., log_config=LOGGING_CONFIG)",
                        "text": "接收标准 `logging.config.dictConfig` 格式字典，可以一次性定制 `uvicorn`、`uvicorn.error`、`uvicorn.access` 以及你自己业务 logger 的格式与输出目标。",
                    },
                    {
                        "target": "统一时间戳与级别前缀（%(levelname)s %(name)s）",
                        "text": "加上统一的 ISO 时间、模块名和日志级别，方便对接 ELK、Loki 或直接 `grep` 排障。",
                    },
                    {
                        "target": "慎用 disable_existing_loggers: True",
                        "text": "在自定义 `dictConfig` 里务必显式设为 `'disable_existing_loggers': False`，否则你在启动 Uvicorn 之前已经初始化好的第三方库 logger 会被静默静音！",
                    },
                ],
                "modify": [
                    {
                        "change": "在现有 Uvicorn 默认日志配置基础上只微调时间戳格式",
                        "how": "复制一份 `cfg = copy.deepcopy(uvicorn.config.LOGGING_CONFIG)`，只改里面的 `formatters['default']['fmt']` 即可，不用从头手写整份字典。",
                    },
                    {
                        "change": "上线生产环境把日志改成一行一条 JSON 方便采集",
                        "how": "配合 `python-json-logger` 把 formatter 类换成 `pythonjsonlogger.jsonlogger.JsonFormatter`。",
                    },
                ],
                "limits": "如果应用外层（如 pytest 或主框架）已经配置过根 logger，随意覆盖 `log_config` 可能导致日志重复打印两遍或丢失；记得控制 `propagate` 和 `disable_existing_loggers`。",
            },
            "https-ssl-self-signed-note": {
                "title": "用临时自签证书短跑本地 HTTPS，验证 Uvicorn 的 ssl_keyfile / ssl_certfile 配置",
                "goal": "本地调试浏览器摄像头权限、OAuth 回调或安全 Cookie 时，常常要求必须是 `https://` 协议。本案例用 `openssl` 临时生成自签证书并填进 `uvicorn.Config`，用 `httpx(verify=False)` 跑通一次真实的本地 TLS 加密请求。",
                "result_summary": "临时生成自签证书并以 HTTPS 启动 Uvicorn，通过 `httpx`（`verify=False`）请求返回 200 OK，并附生产安全提醒。",
                "explain": [
                    {
                        "target": "ssl_keyfile 与 ssl_certfile 两个核心参数",
                        "text": "把私钥文件（`.key`）和证书文件（`.crt`/`.pem`）路径传给 `uvicorn.Config`，Uvicorn 就会自动把监听端口升级为 HTTPS TLS 加密服务。",
                    },
                    {
                        "target": "为什么本地测试客户端要传 verify=False？",
                        "text": "自签证书不是由权威机构（CA）颁发的，客户端默认会拒绝信任；仅在本地临时测试时传 `verify=False`（或把临时证书路径传给 `verify=str(cert_path)` 更安全）。",
                    },
                    {
                        "target": "生产环境的标准 HTTPS 架构",
                        "text": "正式上线通常不在 Uvicorn 里直接挂证书，而是由最外层的 Nginx / Caddy / Cloudflare / 云负载均衡统一终结 HTTPS（TLS Termination），内网再转发给 Uvicorn。",
                    },
                ],
                "modify": [
                    {
                        "change": "在本地测试里验证自签证书本身，而不是盲目关闭全部校验",
                        "how": "把 `httpx.get(url, verify=False)` 改成 `httpx.get(url, verify=str(cert_path))`，既信任临时证书又保持严格校验。",
                    },
                    {
                        "change": "用 `mkcert` 生成受本机浏览器信任的本地开发证书（浏览器不弹红色警告）",
                        "how": "装好 `mkcert` 运行 `mkcert localhost 127.0.0.1`，把生成的 `.pem` 填进 `uvicorn app:app --ssl-keyfile ... --ssl-certfile ...`。",
                    },
                ],
                "limits": "本案例依赖系统命令行 `openssl` 生成临时证书；自签证书和 `verify=False` 严禁用于任何正式生产环境，以免遭受中间人攻击。",
            },
        },
    },
    "api-serving/vllm": {
        "taxonomy": [
            {
                "id": "offline",
                "name": "本地离线推理与采样控制（需 GPU）",
                "description": "在拥有 NVIDIA GPU 的机器上用 `LLM.generate()` 直接拉起高速离线推理：调节温度与 top_p、套用对话模板，以及强制结构化 JSON 输出。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["generate", "单条离线补全"],
                    ["sampling", "采样参数与结构化约束"],
                    ["chat", "套用 Chat 对话模板"],
                ],
            },
            {
                "id": "server",
                "name": "一键启动 OpenAI 兼容推理服务",
                "description": "用 `vllm serve` 把开源大模型包装成完全兼容 OpenAI 协议的 HTTP 接口，让现有代码零改动无缝切换。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["serve", "vllm serve 启动与对接"],
                ],
            },
            {
                "id": "batch",
                "name": "高吞吐批量推理与流式输出概念",
                "description": "一次喂入多条提示词发挥 vLLM 连续批处理（PagedAttention）吞吐优势，并理清离线批跑 vs 服务端流式的适用分工。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["batch", "多 Prompt 批量生成"],
                    ["stream", "流式输出路径对照"],
                ],
            },
            {
                "id": "common",
                "name": "本机 vLLM 硬件与环境探测",
                "description": "先诚实检查当前机器能不能导入 vLLM、有没有适配 GPU，绝不假装推理成功。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["probe", "环境与 GPU 可用性探测"],
                ],
            },
        ],
        "cases": {
            "env-probe-vllm": {
                "title": "环境自检：诚实探测本机能否导入 vLLM（避免在 Mac 上瞎折腾）",
                "goal": "vLLM 是专为 Linux + NVIDIA CUDA 显卡打造的超高吞吐推理引擎，在普通 Mac（Apple Silicon）或纯 CPU 机器上通常无法直接跑官方 GPU 路径。动手写推理代码前先跑一遍环境探针，几秒看清当前机器能不能用。",
                "result_summary": "探测并打印 `vllm` 的可导入状态、详细原因及默认模型 ID，不可用时诚实报告而不假装成功。",
                "explain": [
                    {
                        "target": "vllm_importable() 清晰区分“没装”和“缺 CUDA”",
                        "text": "尝试导入 `vllm` 并打印版本号或真实失败原因，让你一眼知道是没安装还是当前平台不支持。",
                    },
                    {
                        "target": "Apple Silicon Mac 上想本地跑开源模型该用什么？",
                        "text": "Mac 统一内存环境首选 `Ollama`、`mlx-lm` 或 `llama.cpp`；Linux 独立 NVIDIA 显卡服务器再上 `vLLM` 榨干吞吐。",
                    },
                    {
                        "target": "统一通过环境变量指定默认测试模型",
                        "text": "通过 `model_id()` 统一读取模型配置，有 GPU 时随时换成 `Qwen/Qwen2.5-1.5B-Instruct` 等任意小模型即可实跑全套案例。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 Linux GPU 服务器上顺手核对 CUDA 与显存容量",
                        "how": "加一句 `import torch; print('cuda=', torch.cuda.is_available(), 'vram_gb=', torch.cuda.get_device_properties(0).total_memory / 1e9 if torch.cuda.is_available() else 0)`。",
                    },
                    {
                        "change": "通过环境变量指定本地离线下载好的模型目录",
                        "how": "运行前执行 `export VLLM_MODEL=/data/models/Qwen2.5-1.5B-Instruct`，无需联网拉 Hugging Face。",
                    },
                ],
                "limits": "官方 vLLM 主力面向 Linux + NVIDIA CUDA（及部分 AMD ROCm / TPU）；Apple Silicon Mac 一般不支持官方 GPU 推理路径，本探针会诚实报告不可用。",
            },
            "offline-generate": {
                "title": "用 LLM.generate() 跑通离线文本补全（无 GPU 时诚实跳过）",
                "goal": "离线批量处理几万条文本（比如给全库文章生成摘要或打标）时，不需要先起一个 HTTP 服务器再发网络请求——直接用 `vllm.LLM(model=...).generate(prompts, params)` 在进程内高速直跑，吞吐拉满！",
                "result_summary": "在具备 vLLM 与 GPU 环境时加载模型并生成非空文本；无 GPU/未安装时诚实打印环境要求并正常退出。",
                "explain": [
                    {
                        "target": "LLM(model=..., trust_remote_code=True)",
                        "text": "初始化 vLLM 离线推理引擎，自动把模型权重加载到显存并预分配 PagedAttention KV Cache 显存池。",
                    },
                    {
                        "target": "outputs = llm.generate([prompt], sampling_params)",
                        "text": "返回 `RequestOutput` 列表，每条生成结果通过 `outputs[0].outputs[0].text` 取出补全文本。",
                    },
                    {
                        "target": "require_vllm() 诚实门控机制",
                        "text": "在无 GPU 的开发机上运行时自动打印缺失的运行前提并干净退出，绝不伪造一段假生成文字。",
                    },
                ],
                "modify": [
                    {
                        "change": "控制 vLLM 显存占用比例，避免和其他进程抢显存 OOM",
                        "how": "初始化时传 `LLM(model=..., gpu_memory_utilization=0.75, max_model_len=4096)`（默认会预占 90% 显存）。",
                    },
                    {
                        "change": "在多卡服务器上开启张量并行（Tensor Parallelism）跑 70B 大模型",
                        "how": "加上参数 `tensor_parallel_size=4`，自动把模型权重切分到 4 张 GPU 卡上协同推理。",
                    },
                ],
                "limits": "实际运行需要支持 CUDA 的 GPU 与足够显存；且首次加载新模型时会从 Hugging Face 或本地目录读取数 GB 权重。",
            },
            "sampling-params-tune": {
                "title": "用 SamplingParams 精细控制生成的“确定性”与“创造力”（temperature / top_p）",
                "goal": "做数据抽取和代码生成希望模型每次输出稳如泰山，写营销文案又希望它多点灵感变化——这些全靠 `SamplingParams` 里的 `temperature`（温度）、`top_p` 和 `max_tokens` 来掌控。",
                "result_summary": "构造 `SamplingParams` 并执行生成，打印采样参数与生成文本；无 vLLM 环境时诚实跳过。",
                "explain": [
                    {
                        "target": "temperature=0.0（贪心解码）vs temperature=0.7～0.9（随机发散）",
                        "text": "温度设为 `0` 时每次都挑概率最高的词，结果最确定、最适合结构化抽取和评测；调高温度会让回答更有变化和文采。",
                    },
                    {
                        "target": "top_p（核采样）与 max_tokens（输出上限）",
                        "text": "`top_p=0.9` 只从累计概率占前 90% 的候选词里抽，砍掉胡言乱语的低概率长尾词；`max_tokens` 防止模型陷入复读机死循环。",
                    },
                    {
                        "target": "stop=['\\n\\n', '###'] 提前刹车词",
                        "text": "一生成到指定的停止词就立刻收手，省 Token 又省延迟。",
                    },
                ],
                "modify": [
                    {
                        "change": "一次为同一个 Prompt 生成 3 个不同候选回答供择优",
                        "how": "在 `SamplingParams` 里设 `n=3, temperature=0.8`，返回结果的 `output.outputs` 就会包含 3 条独立候选。",
                    },
                    {
                        "change": "压制模型反复车轱辘话（复读机现象）",
                        "how": "适当加上 `repetition_penalty=1.1`（或 `presence_penalty=0.2`）。",
                    },
                ],
                "limits": "部分采样参数名称与校验规则（例如 `temperature=0` 时不允许 `n > 1`）随 vLLM 版本偶有微调，跨版本升级时注意看参数报错提示。",
            },
            "guided-decoding-notes": {
                "title": "用 Guided Decoding（引导解码）在采样层强迫开源模型 100% 吐出合法 JSON",
                "goal": "很多开源小模型你哪怕在 Prompt 里哀求十遍“只输出 JSON”，它还是会在开头加一句“好的，以下是 JSON：”把程序搞崩！vLLM 的 Guided Decoding 直接在底层词表采样阶段屏蔽非法字符，从数学上保证模型吐出来的每个字都严格符合你的 JSON Schema。",
                "result_summary": "具备 vLLM 环境时尝试带 JSON Schema 约束的引导解码；无 GPU 时打印完整可复制参数代码而不伪造成功。",
                "explain": [
                    {
                        "target": "为什么 Guided Decoding 比“写 Prompt 祈祷”靠谱得多？",
                        "text": "它在生成每一个 Token 前，根据 JSON Schema 状态机把所有不合法的候选 Token 概率直接清零（Logits Masking），模型压根没有机会吐出多余废话或错字段名。",
                    },
                    {
                        "target": "无缝对接 Pydantic 模型的 .model_json_schema()",
                        "text": "写好 Pydantic 类后直接调用 `MyModel.model_json_schema()` 就能生成标准约束 Schema 喂给 vLLM，零手写 JSON Schema。",
                    },
                    {
                        "target": "除了 JSON，还支持正则表达式和固定枚举选项",
                        "text": "同样支持 `guided_choice=['positive', 'negative', 'neutral']` 或 `guided_regex`，做分类打标极快极稳。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 `vllm serve` 的 OpenAI 兼容接口里通过 HTTP 触发 Guided Decoding",
                        "how": "用 OpenAI SDK 调用时传 `extra_body={'guided_json': MyModel.model_json_schema()}`（或新版 `response_format={'type': 'json_schema', ...}`）。",
                    },
                    {
                        "change": "限制模型只输出指定的几个分类标签之一",
                        "how": "把 `guided_json` 换成 `guided_choice=['billing', 'technical', 'account']`。",
                    },
                ],
                "limits": "Guided Decoding 在 vLLM 0.5 → 0.6 → 0.8 之间经历过参数名演进（如 `GuidedDecodingParams` vs `StructuredOutputsParams`），实际部署请以当前安装版本的参数签名为准。",
            },
            "chat-template-generate": {
                "title": "套用模型自带的 Chat 模板（apply_chat_template），别把对话模型当续写模型用",
                "goal": "为什么把一句「法国首都是哪里？」直接扔给 Instruct 对话模型做 `generate()`，它有时不回答问题反而接着往下续写「英国首都是哪里？」？因为对话模型训练时吃的是带特殊角色标签的格式！用 `tokenizer.apply_chat_template(messages)` 自动拼成模型最认得的标准格式，回答质量立刻天壤之别。",
                "result_summary": "调用模型 tokenizer 的 `apply_chat_template` 组装对话提示词再送入 `llm.generate()`，打印模板前缀与回复；无 GPU 时诚实跳过。",
                "explain": [
                    {
                        "target": "tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)",
                        "text": "不同开源模型（Qwen、Llama 3、Mistral）用的角色暗号五花八门（`<|im_start|>`、`<|begin_of_text|>` 等）；调这个函数会自动读取模型自带的 `tokenizer_config.json` 模板，绝不拼错暗号。",
                    },
                    {
                        "target": "add_generation_prompt=True 至关重要",
                        "text": "它会在末尾自动补上「轮到助手开口了」的引导前缀（如 `<|im_start|>assistant\\n`），告诉模型现在该回答而不是继续替用户提问。",
                    },
                    {
                        "target": "新版 vLLM 还提供了更省事的 llm.chat(messages)",
                        "text": "如果你不想手动拿 tokenizer 调模板，新版 vLLM 直接支持 `llm.chat(messages, sampling_params)` 一步到位。",
                    },
                ],
                "modify": [
                    {
                        "change": "直接用高层快捷方法 `llm.chat()` 替代手调 `apply_chat_template`",
                        "how": "写成 `outputs = llm.chat(messages=[{'role': 'user', 'content': '你好'}], sampling_params=params)`。",
                    },
                    {
                        "change": "对支持思考模式的模型（如 Qwen3/DeepSeek-R1）控制是否开启思考链",
                        "how": "可在 `apply_chat_template(..., enable_thinking=False)` 或 `chat_template_kwargs` 里按需开关。",
                    },
                ],
                "limits": "依赖所选模型的 `tokenizer_config.json` 中内置了 `chat_template` 字段；纯基座模型（Base Model，非 Instruct/Chat 版）通常不带对话模板，直接调用会报错。",
            },
            "openai-server-launch-notes": {
                "title": "一行 vllm serve 启动 OpenAI 兼容推理服务，现有代码零改动无缝切换",
                "goal": "在公司 GPU 服务器上部署开源大模型给全团队用，最省事的姿势就是 `vllm serve <模型名>`！它直接暴露标准的 `/v1/chat/completions` 接口，团队里原来调 OpenAI SDK、LangChain、Instructor 的所有代码只要改一下 `base_url` 和 `model` 就能无缝接入。",
                "result_summary": "打印当前环境探测状态、完整的 `vllm serve` 启动命令及标准 OpenAI Python SDK 对接代码示例（不后台强拉 GPU 服务）。",
                "explain": [
                    {
                        "target": "vllm serve Qwen/Qwen2.5-7B-Instruct --port 8000",
                        "text": "一条命令就能拉起支持连续批处理（Continuous Batching）、流式输出、Function Calling 和多并发的高性能推理服务。",
                    },
                    {
                        "target": "客户端只需把 base_url 指向 http://host:8000/v1",
                        "text": "原生 `OpenAI(base_url='http://localhost:8000/v1', api_key='EMPTY')` 直接可用，完全不需要学习任何私有推理 SDK。",
                    },
                    {
                        "target": "生产上线记得配 --api-key 和 --served-model-name",
                        "text": "用 `--api-key` 加上访问鉴权防内网裸奔，用 `--served-model-name my-qwen` 给冗长的本地磁盘路径起个清爽的对外模型别名。",
                    },
                ],
                "modify": [
                    {
                        "change": "在多卡服务器上启动并开启工具调用解析支持",
                        "how": "追加 `--tensor-parallel-size 2 --enable-auto-tool-choice --tool-call-parser hermes`（不同模型对应不同 parser）。",
                    },
                    {
                        "change": "给客户端代码加上环境变量切换，做到本地/云端一套代码通用",
                        "how": "通过 `OPENAI_BASE_URL` 和 `OPENAI_MODEL` 注入地址和模型名，切回云端 OpenAI 或自建 vLLM 一行代码不改。",
                    },
                ],
                "limits": "本案例不会在本地强行拉起后台 GPU 守护进程，仅输出完整可直接复制的部署命令与客户端调用示例；实际部署需具备兼容 GPU 环境。",
            },
            "batch-prompts-generate": {
                "title": "批量喂入多个 Prompt 一次 generate()：榨干 GPU 吞吐的正确姿势",
                "goal": "如果你把 1000 条待处理文本写进 `for` 循环一条条调 `llm.generate([p])`，GPU 90% 的算力都在空转！把整批列表 `prompts = [p1, p2, p3, ...]` 一次性塞给 `llm.generate(prompts, params)`，vLLM 会用连续批处理把显存和算力同时吃满，速度能快上十几倍。",
                "result_summary": "将 3 条算术提示词组成列表一次性传入 `llm.generate()`，有 GPU 时验证返回 3 条对应结果，无环境时诚实跳过。",
                "explain": [
                    {
                        "target": "一次传列表：llm.generate(prompts, sampling_params)",
                        "text": "vLLM 内部的调度器会自动把长度不一的提示词动态拼批（Continuous Batching），短的先吐完立刻空出显存给排队的下一条，绝不会像传统静态批处理那样互相干等。",
                    },
                    {
                        "target": "返回结果严格保持输入列表顺序",
                        "text": "哪怕第 3 条比第 1 条先算完，最终返回的 `outputs` 列表顺序依然与你传入的 `prompts` 一一对应，放心直接 `zip(prompts, outputs)`。",
                    },
                    {
                        "target": "离线大数据清洗/标注的性价比之王",
                        "text": "相比一条条走 HTTP API，离线批量 `llm.generate()` 省掉网络往返和并发排队开销，单卡每小时就能跑完数万条短文本。",
                    },
                ],
                "modify": [
                    {
                        "change": "把 10 万条数据按每批 2000 条分块喂给 `generate()` 并定期存盘断点续跑",
                        "how": "外层按 `2000` 切片循环调用 `llm.generate(chunk, params)`，每跑完一批就追加写进 `.jsonl` 文件，中途断电也不前功尽弃。",
                    },
                    {
                        "change": "为不同 Prompt 分别指定不同的 `SamplingParams`",
                        "how": "`llm.generate(prompts, [params1, params2, params3])` 支持传入与 `prompts` 等长的参数列表，实现同批不同采样策略。",
                    },
                ],
                "limits": "实际吞吐提升高度依赖 GPU 算力与显存带宽；无 GPU 环境下本案例会诚实跳过。",
            },
            "streaming-generate-concept": {
                "title": "理清流式输出两条路：服务端走 OpenAI stream=True，离线批跑用 LLM.generate()",
                "goal": "新手用 vLLM 时常问：“为什么离线 `LLM.generate()` 不能像 ChatGPT 那样一个字一个字 `yield` 出来？”因为离线 `LLM` 对象是为**大批量吞吐**设计的，而面向用户的逐字流式交互应该起 `vllm serve`（或用底层 `AsyncLLMEngine`）走标准 `stream=True`！",
                "result_summary": "清晰对比服务端流式路径与离线短生成对照：有 GPU 时跑通离线对照输出，无环境时诚实跳过。",
                "explain": [
                    {
                        "target": "面向终端用户交互：首选 vllm serve + OpenAI(stream=True)",
                        "text": "把 vLLM 当独立推理服务跑起来，业务后端用普通 OpenAI SDK 开 `stream=True` 逐字消费并转成 SSE 推给前端——解耦、稳健、易扩容。",
                    },
                    {
                        "target": "进程内需要逐 Token 流式：改用 AsyncLLMEngine",
                        "text": "如果一定要在同一个 Python 异步进程内直接逐 Token `async for` 消费，需使用 `vllm.AsyncLLMEngine`（`vllm serve` 底层用的就是它）。",
                    },
                    {
                        "target": "离线批处理（LLM.generate）：专注总吞吐而非首字延迟",
                        "text": "后台跑评测集、批量翻译文档时没人盯着屏幕看打字机，用离线批跑把总耗时压到最短才是王道。",
                    },
                ],
                "modify": [
                    {
                        "change": "对接 `vllm serve` 跑通真正的逐 Token 打字机输出",
                        "how": "用 `client = OpenAI(base_url='http://localhost:8000/v1', api_key='EMPTY')`，调用 `for chunk in client.chat.completions.create(model=..., messages=..., stream=True): print(chunk.choices[0].delta.content or '', end='', flush=True)`。",
                    },
                    {
                        "change": "开启流式时顺带在最后一帧拿到精确 Token 统计",
                        "how": "调用时多加 `stream_options={'include_usage': True}`。",
                    },
                ],
                "limits": "离线 `LLM.generate()` API 本身不是逐 Token 流式接口；如果业务需要低延迟打字机体验，请部署 `vllm serve` 或使用 `AsyncLLMEngine`。",
            },
        },
    },
    "model-loading-training/torch": {
        "taxonomy": [
            {
                "id": "tensor",
                "name": "张量基础与自动选设备（CPU / GPU）",
                "description": "认识 PyTorch 的核心数据容器“张量（Tensor）”：做矩阵乘法、变形，以及写一段无论有没有显卡都能自动适配的设备选择代码。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["ops", "张量创建与矩阵运算"],
                    ["device", "自动选择 CUDA / CPU"],
                ],
            },
            {
                "id": "autograd",
                "name": "自动求导与推理省内存（no_grad）",
                "description": "亲眼看到 PyTorch 如何一行 `.backward()` 自动算出梯度，以及做线上推理时为什么一定要包一层 `torch.no_grad()`。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["grad", "自动反向传播求梯度"],
                    ["infer", "推理禁用梯度省显存"],
                ],
            },
            {
                "id": "nn",
                "name": "搭神经网络、训练循环与权重保存",
                "description": "走完深度学习完整五步闭环：自定义 `nn.Module` 网络、用 `DataLoader` 按批喂数据、算损失更新一步权重、跑通小训练循环，最后把学好的权重存盘再读回。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["module", "自定义网络（nn.Module）"],
                    ["train", "完整 CPU 小训练循环"],
                    ["data", "按批次加载（DataLoader）"],
                    ["ckpt", "保存与加载权重"],
                    ["optim", "损失函数与优化器一步更新"],
                ],
            },
        ],
        "cases": {
            "tensor-basics-ops": {
                "title": "张量（Tensor）入门：创建二维矩阵、用 @ 做矩阵乘法并重塑形状",
                "goal": "PyTorch 里的“张量（Tensor）”你可以直接把它理解成**“能跑在 GPU 上、还能自动求导的超级 NumPy 数组”**。本案例用最简代码演示创建浮点张量、矩阵相乘（`@`）和 `reshape(-1)` 拉平。",
                "result_summary": "对 `(2, 2)` 与 `(2, 3)` 张量执行矩阵乘法得到形状 `[2, 3]`，拉平校验前两项精确等于 `[1.0, 2.0]`。",
                "explain": [
                    {
                        "target": "c = a @ b 矩阵乘法",
                        "text": "`@` 是 Python 标准的矩阵乘法运算符（等价于 `torch.matmul(a, b)`）：`(2, 2)` 乘 `(2, 3)` 得到 `(2, 3)`，这是神经网络全连接层和注意力机制最核心的运算。",
                    },
                    {
                        "target": "c.reshape(-1) 自动推算维度拉成一维",
                        "text": "传 `-1` 表示“这一维长度请 PyTorch 帮我自动算”，把 2×3 矩阵直接摊平成长度为 6 的一维向量。",
                    },
                    {
                        "target": "torch.allclose() 比较浮点张量更靠谱",
                        "text": "浮点数计算常有极微小的精度尾差，写断言时用 `torch.allclose(a, b)` 而不是 `==` 才不会误报错。",
                    },
                ],
                "modify": [
                    {
                        "change": "和 NumPy 数组零拷贝互相转换",
                        "how": "NumPy 转张量用 `torch.from_numpy(arr)`，CPU 张量转 NumPy 用 `t.detach().numpy()`。",
                    },
                    {
                        "change": "用 `torch.float16` 或 `torch.bfloat16` 半精度节省一半内存",
                        "how": "创建或转换时指定 `dtype=torch.bfloat16`，如 `a = a.to(torch.bfloat16)`。",
                    },
                ],
                "limits": "超大张量乘法会瞬间吃满内存或显存；另外注意整数张量（`int64`）与浮点张量（`float32`）做矩阵乘法时不会自动隐式转浮点，需要显式 `.float()` 对齐类型。",
            },
            "device-cpu-select": {
                "title": "写一段全平台通用的设备选择代码：有 CUDA 显卡用 GPU，没有自动回退 CPU",
                "goal": "写死 `.cuda()` 的代码一拿到没显卡的笔记本上就当场崩溃！养成第一行先探测 `device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')` 的好习惯，后续建张量和挪模型全用 `device=device`，一套代码通吃笔记本和算力集群。",
                "result_summary": "自动检测本机 CUDA 可用性并选定目标 `device`，在对应设备上创建全 1 张量并断言 `x.device.type` 完全一致。",
                "explain": [
                    {
                        "target": "torch.device('cuda' if torch.cuda.is_available() else 'cpu')",
                        "text": "有 NVIDIA 显卡就自动切到 `cuda`，没显卡就稳稳留在 `cpu`，无需手动改代码。",
                    },
                    {
                        "target": "直接在目标设备上创建张量（device=device）",
                        "text": "相比先在 CPU 建好再 `.to(device)` 拷贝过去，直接传 `device=device` 省去一次额外内存搬运。",
                    },
                    {
                        "target": "铁律：参与运算的两个张量必须在同一个设备上",
                        "text": "如果模型在 `cuda` 而输入数据留在 `cpu`，前向传播会立刻报经典的 `Expected all tensors to be on the same device` 错误。",
                    },
                ],
                "modify": [
                    {
                        "change": "同时兼容苹果芯片 Mac 的 GPU 加速（MPS）",
                        "how": "写成 `device = torch.device('cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu')`。",
                    },
                    {
                        "change": "把已有模型和输入批次一起搬到目标设备",
                        "how": "调用 `model = model.to(device)` 以及在训练循环里 `x, y = x.to(device), y.to(device)`。",
                    },
                ],
                "limits": "本案例库默认保证在纯 CPU 环境下也能 100% 可复现跑通；若在多卡机器上需指定特定某张卡，应显式写成 `torch.device('cuda:1')`。",
            },
            "autograd-backward": {
                "title": "亲眼看懂自动微分（autograd）：一行 y.backward() 自动算出精确梯度",
                "goal": "训练神经网络的核心是“算损失对每个参数的导数（梯度），然后顺着梯度把参数调准”。PyTorch 的 `autograd` 引擎让你完全不用手推导数公式——只要开启 `requires_grad=True`，调用 `y.backward()` 就能瞬间把每个参数的梯度算进 `.grad`。",
                "result_summary": "对 $y = \\sum x_i^2$（$x = [1.0, 2.0]$）调用 `y.backward()`，断言自动求得的 `x.grad` 精确等于 $2x = [2.0, 4.0]$。",
                "explain": [
                    {
                        "target": "requires_grad=True 打开“计算图记录仪”",
                        "text": "只要张量开了这个开关，PyTorch 就会在背后悄悄记下对它做过的每一次加减乘除，搭出一张动态计算图（`nn.Module` 的参数默认自动开启）。",
                    },
                    {
                        "target": "y.backward() 从结果一路反向求导",
                        "text": "因为 $y = x_0^2 + x_1^2$，数学上导数是 $2x$；调用 `backward()` 后结果自动存进 `x.grad`，正好是 `[2.0, 4.0]`。",
                    },
                    {
                        "target": "重要习惯：多轮训练里每次 backward 前记得清零梯度！",
                        "text": "PyTorch 默认会把每次 `backward()` 算出的新梯度**累加**到旧的 `.grad` 上（方便做梯度累积），普通训练每步务必先调 `opt.zero_grad()` 清零。",
                    },
                ],
                "modify": [
                    {
                        "change": "对同一张计算图连续做两次反向传播（调试用）",
                        "how": "第一次调用 `y.backward(retain_graph=True)` 保留计算图不立即销毁，且注意清零 `x.grad.zero_()`。",
                    },
                    {
                        "change": "只算某个中间表达式的梯度而不写入 `.grad` 属性",
                        "how": "使用函数式接口 `grads = torch.autograd.grad(y, x)` 直接拿回梯度张量。",
                    },
                ],
                "limits": "直接调用无参的 `y.backward()` 要求 `y` 必须是单个标量（例如总 loss）；如果 `y` 是向量或矩阵，必须先 `.sum()` / `.mean()` 聚合成标量，或显式传入同形状的 `grad_tensors` 权重。",
            },
            "no-grad-inference": {
                "title": "做线上预测必加 with torch.no_grad()：禁用梯度跟踪，省显存又提速",
                "goal": "模型训练完拿去上线做推理预测时，根本不需要反向求导！如果不加保护直接调 `model(x)`，PyTorch 依然会傻傻地在后台保存海量中间激活值建计算图，白白吃掉几倍显存甚至直接 OOM。包一层 `with torch.no_grad():`，立竿见影省内存又提速。",
                "result_summary": "在 `torch.no_grad()` 上下文内执行 `nn.Linear` 前向计算，断言输出张量的 `requires_grad` 为 `False`（未构建计算图）。",
                "explain": [
                    {
                        "target": "with torch.no_grad(): 临时关闭自动求导记录",
                        "text": "哪怕模型参数本身带有 `requires_grad=True`，在这个代码块里算出来的任何结果都不会记录计算图（`y.requires_grad is False`），极大降低显存峰值。",
                    },
                    {
                        "target": "上线推理黄金组合：model.eval() + with torch.no_grad():",
                        "text": "`no_grad()` 负责不建图省显存，而 `model.eval()` 负责关掉 Dropout 随机丢弃并固定 BatchNorm 统计量——两者缺一不可！",
                    },
                    {
                        "target": "追求极致速度还可以用更强的 torch.inference_mode()",
                        "text": "PyTorch 1.9+ 提供了 `with torch.inference_mode():`，比 `no_grad()` 更彻底地跳过版本计数开销，纯推理场景更快。",
                    },
                ],
                "modify": [
                    {
                        "change": "用装饰器写法直接保护整个推理函数",
                        "how": "在预测函数头上直接贴 `@torch.no_grad()`（或 `@torch.inference_mode()`），省去一层缩进。",
                    },
                    {
                        "change": "把 `model.eval()` 和 `torch.inference_mode()` 组合写成标准推理模板",
                        "how": "先调 `model.eval()`，再 `with torch.inference_mode(): preds = model(x)`。",
                    },
                ],
                "limits": "在 `torch.no_grad()` 上下文里算出来的张量没有计算图，不能对它调用 `.backward()`（否则会报 `does not require grad` 错误）；切勿误把训练的前向传播包进 `no_grad()` 里。",
            },
            "nn-module-forward": {
                "title": "继承 nn.Module 搭一个两层神经网络（TinyMLP），走通标准前向传播",
                "goal": "无论是最简单的两层全连接网络，还是千亿参数的 Transformer 大模型，在 PyTorch 里都是继承 `nn.Module` 写出来的！只要记住两个方法：`__init__` 里组装零件、`forward` 里规定数据怎么流过去，你就掌握了 PyTorch 搭模型的全部秘密。",
                "result_summary": "定义两层 `TinyMLP`（8 → 16 → ReLU → 2），喂入形状 `(4, 8)` 的批量输入，断言前向输出形状精确为 `(4, 2)`。",
                "explain": [
                    {
                        "target": "super().__init__() 千万别忘写",
                        "text": "必须在 `__init__` 第一行调用 `super().__init__()`，否则后续挂在 `self` 上的网络层无法注册进模型参数列表，训练时优化器根本找不到权重！",
                    },
                    {
                        "target": "nn.Sequential 把顺序堆叠的层串成一根管道",
                        "text": "`Linear(8, 16) → ReLU() → Linear(16, 2)` 按顺序依次执行，代码干净利落；有分支或残差连接时再在 `forward()` 里手写逻辑。",
                    },
                    {
                        "target": "调用模型写 m(x)，不要直接写 m.forward(x)",
                        "text": "`m(x)` 除了执行 `forward()`，还会触发 PyTorch 注册的各类前向/后向钩子（Hooks），这是官方强制推荐的调用方式。",
                    },
                ],
                "modify": [
                    {
                        "change": "在隐藏层中间加入 Dropout 防止小数据集过拟合",
                        "how": "在 `nn.ReLU()` 后面插入 `nn.Dropout(p=0.2)`，注意训练时用 `m.train()`、评估时用 `m.eval()`。",
                    },
                    {
                        "change": "查看自定义网络总共有多少个可训练参数",
                        "how": "打印 `sum(p.numel() for p in m.parameters() if p.requires_grad)`，本例为 `8*16+16 + 16*2+2 = 178` 个参数。",
                    },
                ],
                "limits": "一旦网络中加入了 `Dropout` 或 `BatchNorm` 等层，训练模式（`m.train()`）和评估模式（`m.eval()`）的前向输出行为会不同，务必在对应阶段正确切换模式。",
            },
            "loss-optimizer-step": {
                "title": "跑通一次标准参数更新：CrossEntropyLoss 算损失 + Adam 优化器走一步",
                "goal": "神经网络到底是怎么“学会”的？核心就是 4 行口诀：`zero_grad()` 清旧账 → `loss = loss_fn(...)` 算有多错 → `loss.backward()` 算该往哪改 → `opt.step()` 真正改权重！本案例用分类损失和 Adam 跑完这一步，并亲眼验证权重确实更新了。",
                "result_summary": "对 `nn.Linear(4, 3)` 执行一步 `CrossEntropyLoss` + `Adam` 更新，断言更新后的 `m.weight` 与更新前不再相等。",
                "explain": [
                    {
                        "target": "CrossEntropyLoss 直接吃原始 logits（不要提前套 Softmax！）",
                        "text": "这是初学者最常踩的坑：`nn.CrossEntropyLoss()` 内部已经自带了数值更稳定的 `LogSoftmax + NLLLoss`，模型最后一层直接输出未归一化的线性分数（logits）喂给它就行。",
                    },
                    {
                        "target": "经典训练四步曲：zero_grad → forward/loss → backward → step",
                        "text": "`opt.zero_grad()` 清空上一步残留梯度，`loss.backward()` 算出当前梯度，`opt.step()` 让 Adam 按学习率 `lr=1e-2` 原地修改每一项权重。",
                    },
                    {
                        "target": "before = m.weight.detach().clone() 做更新前后对比",
                        "text": "因为 `opt.step()` 是原地修改张量，必须先 `.detach().clone()` 拷贝一份快照，才能在更新后断言权重确实发生了变化。",
                    },
                ],
                "modify": [
                    {
                        "change": "换用现代大模型训练标配的 `AdamW`（解耦权重衰减）",
                        "how": "把 `torch.optim.Adam(m.parameters(), lr=1e-2)` 换成 `torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=0.01)`。",
                    },
                    {
                        "change": "防止深层网络梯度爆炸，在 `step()` 前加一行梯度裁剪",
                        "how": "在 `loss.backward()` 和 `opt.step()` 之间插入 `torch.nn.utils.clip_grad_norm_(m.parameters(), max_norm=1.0)`。",
                    },
                ],
                "limits": "本案例只用随机假数据演示“单步更新”的 API 流程与权重变化验证，并不构成真实收敛训练；完整收敛循环请看 `tiny-train-loop-cpu` 案例。",
            },
            "tiny-train-loop-cpu": {
                "title": "15 行完整 CPU 小训练循环：用线性层 + SGD 从零学会 y = 2x",
                "goal": "把模型、损失函数、优化器和循环拼在一起，亲眼看着损失值（Loss）一步步掉到接近 0、随机初始化的权重自动学成 `2.0`！这个在 CPU 上几十毫秒跑完的“麻雀虽小五脏俱全”循环，就是一切大模型训练脚本的原型。",
                "result_summary": "在 32 个合成样本上用 `nn.Linear(1, 1)` + `MSELoss` + `SGD(lr=0.1)` 训练多步，验证末轮损失显著低于初始损失且逼近目标规律 $y=2x$。",
                "explain": [
                    {
                        "target": "torch.manual_seed(0) 固定随机种子确保可复现",
                        "text": "每次新建 `nn.Linear` 权重都是随机初始化的；固定种子后，每次跑这组实验的初始损失和下降曲线完全一致，方便对照调参。",
                    },
                    {
                        "target": "MSELoss（均方误差）专治连续数值回归任务",
                        "text": "预测房价、温度或这里的 $y = 2x$ 连续值用 `MSELoss`；做多分类选类别才用 `CrossEntropyLoss`。",
                    },
                    {
                        "target": "用 loss.item() 把单值张量转成普通 Python float 再存列表",
                        "text": "千万别把张量 `loss` 直接 `losses.append(loss)`！直接存张量会把整张计算图一直拽在内存里引发严重内存泄漏，必须调 `.item()` 取出纯浮点数。",
                    },
                ],
                "modify": [
                    {
                        "change": "打印模型最终学出来的斜率 `weight` 和截距 `bias`，看看离 2 和 0 有多近",
                        "how": "训练循环结束后加一句 `print(f'w={model.weight.item():.4f}, b={model.bias.item():.4f}')`。",
                    },
                    {
                        "change": "加上学习率衰减调度器（Scheduler）让后期收敛更稳",
                        "how": "配 `sched = torch.optim.lr_scheduler.StepLR(opt, step_size=20, gamma=0.5)`，每轮结束调用 `sched.step()`。",
                    },
                ],
                "limits": "本案例使用的是无噪声的理想合成直线玩具数据，仅用于完整演示端到端训练闭环；真实业务训练还需划分验证集、加早停（Early Stopping）与定期保存检查点。",
            },
            "dataloader-batch": {
                "title": "用 TensorDataset + DataLoader 按批次（Batch）切分和迭代数据",
                "goal": "真实数据集动辄几万几十万条，不可能一口气全塞进显存算梯度。把特征 `x` 和标签 `y` 打包成 `TensorDataset` 交给 `DataLoader(batch_size=4)`，它自动帮你切批、洗牌（shuffle），还能轻松开多进程预读数据。",
                "result_summary": "将 10 条样本按 `batch_size=4` 切分为 3 个批次（前两批各 4 条，末批 2 条），断言批次数与末批形状完全正确。",
                "explain": [
                    {
                        "target": "TensorDataset(x, y) 把特征和标签按行对齐捆绑",
                        "text": "要求 `x` 和 `y` 的第 0 维样本数完全相等；每次按索引取样本时自动返回 `(x[i], y[i])` 一对。",
                    },
                    {
                        "target": "10 条样本按 batch_size=4 切成 [4, 4, 2] 三批",
                        "text": "默认 `drop_last=False` 会保留最后不足一整批的 2 条样本；如果某些网络层（如 BatchNorm）不允许末批只有 1 条样本，可以把 `drop_last=True` 丢弃零头。",
                    },
                    {
                        "target": "训练集务必开 shuffle=True，验证/测试集保持 shuffle=False",
                        "text": "训练时每轮随机打乱顺序能防止模型死记数据排列规律，验证时关闭洗牌方便按顺序核对预测结果。",
                    },
                ],
                "modify": [
                    {
                        "change": "开启每轮随机洗牌并丢弃不完整的尾批",
                        "how": "写成 `DataLoader(TensorDataset(x, y), batch_size=4, shuffle=True, drop_last=True)`。",
                    },
                    {
                        "change": "处理图片文件或变长文本时自定义 Dataset 类",
                        "how": "继承 `torch.utils.data.Dataset`，实现 `__len__` 和 `__getitem__(self, idx)` 按需懒加载单条样本，再交给同一个 `DataLoader`。",
                    },
                ],
                "limits": "在 macOS、Windows 或 Jupyter Notebook 中设置 `num_workers > 0` 多进程加载时，代码必须放在 `if __name__ == '__main__':` 保护块内，否则容易触发子进程递归报错。",
            },
            "save-load-state-dict": {
                "title": "模型权重保存与加载标准姿势：只存 state_dict，不存整个模型对象",
                "goal": "好不容易把模型训好了，怎么存到磁盘明天继续用？PyTorch 官方强烈推荐只保存参数字典 `torch.save(m.state_dict(), path)`，加载时先新建同结构模型再 `m2.load_state_dict(...)`——相比直接存整个模型对象，跨目录重构代码完全不怕反序列化报错！",
                "result_summary": "将 `nn.Linear(3, 2)` 的 `state_dict` 写入临时 `.pt` 文件再加载到全新实例 `m2`，验证权重参数往返 100% 一致。",
                "explain": [
                    {
                        "target": "m.state_dict() 只是一个“层名 → 权重张量”的有序字典",
                        "text": "比如 `{'weight': tensor(...), 'bias': tensor(...)}`：它不绑定具体的 Python 文件路径或类定义，未来你重命名脚本或挪文件夹依然能顺利读回来。",
                    },
                    {
                        "target": "torch.load(..., weights_only=True) 安全加载防恶意代码",
                        "text": "传统 `pickle` 反序列化存在执行任意代码的安全风险；现代 PyTorch 强烈推荐加载纯权重文件时加上 `weights_only=True`（或在更严苛场景直接用 `safetensors`）。",
                    },
                    {
                        "target": "完整检查点（Checkpoint）可把优化器状态和 epoch 一起打包",
                        "text": "想中途断电续训时，把 `{'epoch': e, 'model': m.state_dict(), 'opt': opt.state_dict()}` 放进同一个字典一次 `torch.save()` 即可。",
                    },
                ],
                "modify": [
                    {
                        "change": "把在 GPU 上训练保存的权重安全加载到没有显卡的 CPU 机器上",
                        "how": "调用 `state = torch.load(path, map_location='cpu', weights_only=True)`，再 `m2.load_state_dict(state)`。",
                    },
                    {
                        "change": "使用更安全、加载更快的 `safetensors` 格式存权重",
                        "how": "安装 `safetensors` 后调用 `save_file(m.state_dict(), 'model.safetensors')` 和 `m2.load_state_dict(load_file('model.safetensors'))`。",
                    },
                ],
                "limits": "加载 `state_dict` 前必须先实例化出**网络结构完全一致**的模型对象；另外在 GPU 机器保存的权重拿到纯 CPU 机器加载时，务必传 `map_location='cpu'`，否则会报 CUDA 不可用错误。",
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

#!/usr/bin/env python3
"""Apply Batch 1 Wave 1A (openai, anthropic, google-genai, ollama) plain-language + P2 depth upgrades."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "model-api/openai": {
        "taxonomy": [
            {
                "id": "chat",
                "name": "发消息对话与实时打字",
                "description": "向大模型发送问题拿回完整回复，或像聊天网页一样边生成边逐字显示。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["basic", "基础问答"], ["stream", "边生成边显示"]]
            },
            {
                "id": "tools",
                "name": "让模型调工具与输出规范数据",
                "description": "让模型主动调用你写的本地函数（如查天气），或强制返回可直接解析的 JSON 结构。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["function", "调用本地函数（Tool Calling）"], ["json", "输出结构化 JSON"]]
            },
            {
                "id": "embeddings",
                "name": "把文字变成数字向量算相似度",
                "description": "把句子转成一串代表语义的数字（向量），用来比较两句话意思有多像，是知识库搜索的基础。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["basic", "语义向量与相似度"]]
            },
            {
                "id": "vision",
                "name": "让模型看懂本地图片",
                "description": "把电脑里的图片转码后发给视觉模型，让它用文字描述图片内容。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [["image", "图片内容识别"]]
            },
            {
                "id": "reliability",
                "name": "遇到限流自动等待重试",
                "description": "当接口太忙返回 429 限流错误时，自动拉长间隔重试，防止程序直接崩掉。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["retry", "自动退避重试"]]
            },
            {
                "id": "responses",
                "name": "新版 Responses 统一接口",
                "description": "体验 OpenAI 新推出的简化入口，用更直白的 input/output_text 完成一次生成。",
                "color": "lime",
                "kind": "outcome",
                "groups": [["basic", "基础调用"]]
            },
            {
                "id": "common",
                "name": "客户端连接与环境切换",
                "description": "用环境变量在官方云接口、本机 Ollama 和离线模拟模式之间无缝切换。",
                "color": "slate",
                "kind": "common",
                "groups": [["client", "客户端连接配置"]]
            }
        ],
        "cases": {
            "chat-basic-completion": {
                "title": "给大模型发一句话，拿到完整文字回复与字数统计",
                "goal": "这是接入大模型最基础的一步：通过 OpenAI 标准对话接口发送一条用户提问，拿到助手的文字回复以及本次消耗的 token（按词元计费的字数单位）统计，同时兼容部分“深度思考模型”把正文放在思考字段里的情况。",
                "result_summary": "打印出非空的助手回复文本以及本次请求的 token 消耗统计（usage）。",
                "explain": [
                    {"target": "chat.completions.create", "text": "OpenAI 最经典的对话生成入口；你需要把对话历史装进 messages 列表，每条消息标明是谁说的（role）和说了什么（content）。"},
                    {"target": "choices[0].message", "text": "模型返回的结果默认装在 choices 列表里，日常单条回复直接取第 0 条里的 message 对象即可。"},
                    {"target": "reasoning 字段回退", "text": "部分本地深度思考模型会把内容先放进 reasoning 字段而让 content 为空，脚本里的兼容读取可以避免拿到空白回复。"}
                ],
                "modify": [
                    {"change": "给助手设定固定身份或回答风格", "how": "在 messages 列表最前面加一条 `{'role': 'system', 'content': '你是简洁的技术顾问，只用三句话回答'}`。"},
                    {"change": "限制回复长度以控制费用", "how": "在调用参数里加上 `max_tokens=200`，防止模型长篇大论。"}
                ],
                "limits": "深度思考模型在消耗大量思考 token 后可能触发长度上限导致正文为空；遇到这种情况需调大 max_tokens 或切换普通对话模型。"
            },
            "chat-stream-tokens": {
                "title": "像聊天网页一样，边生成边逐字打印模型回复（流式输出）",
                "goal": "如果等大模型把几百字全部写完才一起显示，用户会干等好几秒。开启流式模式（stream=True）后，模型每吐出几个字就会立刻推给客户端，终端可以实时打字般显示，同时把碎片拼成完整回复。",
                "result_summary": "终端按字块实时滚动打印回复内容，最后汇总输出完整的拼接文本。",
                "explain": [
                    {"target": "stream=True", "text": "开启流式传输开关后，接口不再一次性返回完整结果，而是返回一个可逐步遍历的片段流（chunk 迭代器）。"},
                    {"target": "chunk.choices[0].delta.content", "text": "每个数据包里的 delta 只包含“这一瞬间新吐出来的几个字”，必须一边打印一边存进列表最后拼起来。"},
                    {"target": "flush=True 实时刷新", "text": "在终端打印增量文本时及时刷新输出缓冲，用户才能立刻看到打字机效果而不是卡到最后一起出现。"}
                ],
                "modify": [
                    {"change": "把流式内容同步推送给网页前端", "how": "把循环里的 `print()` 换成 FastAPI 的 `yield`，即可无缝做成网页端的实时打字机。"},
                    {"change": "同时展示思考模型的推理过程", "how": "在循环里检查 `delta` 是否有 `reasoning` 字段，有的话先用灰色字打印思考过程。"}
                ],
                "limits": "不同第三方兼容网关对流式末尾的用量统计（usage）支持不一致，如需统计 token 需传入 `stream_options={'include_usage': True}` 并做空值保护。"
            },
            "client-env-resolve": {
                "title": "自动识别运行环境：在云端 API、本机 Ollama 和离线模拟间切换",
                "goal": "写 AI 脚本时，开发测试阶段常想免费跑本机模型或离线模拟，上线后再切回付费云端 API。本案例封装了一个客户端自动探测逻辑：优先读取你的 API Key，没配就自动连本机 Ollama，都没有则降级为离线模拟（Mock）。",
                "result_summary": "打印当前自动选中的运行模式（mode）、实际请求地址（base_url）和默认模型名称。",
                "explain": [
                    {"target": "四级自动降级顺序", "text": "按“强制模拟 → 配置了官方 Key/自定义网关 → 本机 Ollama /v1 接口 → 离线模拟通道”的顺序依次尝试，做到零配置也能跑通脚本。"},
                    {"target": "OPENAI_MODEL 默认值", "text": "当环境变量未指定模型名时，连本机自动用轻量模型（如 qwen3.5:2b），连官方云默认用高性价比的 gpt-4o-mini。"},
                    {"target": "MockTransport 离线通道", "text": "在没网没密钥的情况下拦截底层 HTTP 请求并返回固定假响应，专门用来验证代码调用格式对不对。"}
                ],
                "modify": [
                    {"change": "强制进入离线模拟模式做单元测试", "how": "在终端先执行 `export OPENAI_FORCE_MOCK=1`，无论本机有没有密钥都会走本地模拟。"},
                    {"change": "接入国内或其他第三方 OpenAI 兼容平台", "how": "同时设置 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL`（指向服务商提供的 `/v1` 接口地址），脚本会自动走自定义网关。"}
                ],
                "limits": "离线模拟模式只用于验证 SDK 调用方式和代码流程，不能反映真实大模型的回答质量或推理能力。"
            },
            "embeddings-cosine-similarity": {
                "title": "把三句话转成语义向量，用数学分数判断哪两句意思更接近",
                "goal": "传统关键词搜索找不到“今天下雨吗”和“天气预报说有雨”的关联，因为字面完全不同。本案例把三句话转换成语义向量（一串表达意思的浮点数），再用余弦相似度打分，直观验证“两句聊天气的话”得分明显高于“聊数据库的话”。",
                "result_summary": "打印向量维度（数字串长度），以及同义天气句与无关数据库句之间的两组相似度对比分数。",
                "explain": [
                    {"target": "embeddings.create", "text": "向嵌入模型批量传入多条文本，模型会为每条文本返回一条固定长度的数字向量（位于 `data[i].embedding`）。"},
                    {"target": "余弦相似度（Cosine Similarity）", "text": "衡量两条向量方向有多一致的指标，范围在 -1 到 1 之间：越接近 1 说明两句话语义越相近。"},
                    {"target": "批量传入 input 列表", "text": "把多条文本放进同一个列表一次发给接口，比循环发多次网络请求快得多，也省开销。"}
                ],
                "modify": [
                    {"change": "改用中文表现更好的开源嵌入模型", "how": "设置 `export OPENAI_EMBED_MODEL=bge-m3`（本机 Ollama 需先拉取 `bge-m3`）。"},
                    {"change": "扩展成小型知识库检索器", "how": "把公司常见问答预先转成向量存下来，用户提问时把问题也转成向量，挑出相似度最高的前 3 条答案。"}
                ],
                "limits": "普通聊天模型不能用来算向量，必须使用专用的嵌入模型（如 text-embedding-3-small 或 bge-m3）；不同模型算出的向量不能混在一起比较。"
            },
            "error-retry-backoff": {
                "title": "接口报 429 限流时自动等待重试，避免批量任务中途崩溃",
                "goal": "短时间连续调用大模型接口时，经常会撞上平台的频率限制（HTTP 429 错误）。本案例用可控的模拟通道故意让前两次请求触发限流，演示如何用“指数退避”（每次等待时间翻倍）优雅重试，在第三次成功拿到结果。",
                "result_summary": "前两次触发 RateLimitError 并自动等待重试，第三次成功收到 `ok-after-retry` 回复。",
                "explain": [
                    {"target": "RateLimitError 异常捕获", "text": "只针对 429 限流这类“稍后再试就能好”的临时错误进行重试，不会把密钥错误（401）或参数错误（400）也死循环重试。"},
                    {"target": "指数退避（Exponential Backoff）", "text": "等待时间按 1s → 2s → 4s 逐步拉长，既给服务器喘息空间，又避免所有客户端同时挤爆接口。"},
                    {"target": "可控 MockTransport 演练", "text": "不用真的去把自己的付费账号刷到限流，就能在本地 100% 复现并验收重试逻辑是否生效。"}
                ],
                "modify": [
                    {"change": "调整最大重试次数与初始等待秒数", "how": "修改循环里的 `max_retries` 和基础 `delay`，批量离线任务可以把重试次数设大一些。"},
                    {"change": "优先遵守服务端返回的 Retry-After 提示", "how": "从异常响应头里读取 `Retry-After` 秒数，若有值就按服务端要求的时间等待。"}
                ],
                "limits": "本案例使用本地模拟通道验证重试机制，并非真实触发云端 429 限流；高并发生产环境建议额外加入随机抖动（jitter）防止重试风暴。"
            },
            "responses-api-basic": {
                "title": "使用新版 Responses 统一接口：一行输入直接拿回生成文本",
                "goal": "OpenAI 推出了更简洁的新一代 `responses.create` 入口，不用像旧接口那样层层翻找 `choices[0].message.content`。本案例演示用 `input` 直接发请求并从 `output_text` 直接拿结果（本机 Ollama 暂未实现该端点时自动走模拟演示）。",
                "result_summary": "返回非空的 `output_text` 文本；若处于本地模拟模式会在输出中如实注明。",
                "explain": [
                    {"target": "client.responses.create", "text": "OpenAI 新一代统一生成入口，把纯对话、内置工具和状态管理整合在一个更直观的接口里。"},
                    {"target": "input 与 output_text", "text": "入参直接传字符串 `input`，出参直接读 `resp.output_text`，大幅减少嵌套取值代码。"},
                    {"target": "诚实的兼容降级", "text": "由于许多第三方兼容网关和本机 Ollama 尚未提供 `/v1/responses` 端点，脚本在无官方 Key 时明确走 Mock 而非伪造云端结果。"}
                ],
                "modify": [
                    {"change": "切换到真实 OpenAI 云端实测", "how": "配置 `export OPENAI_API_KEY=sk-...` 并取消 `OPENAI_FORCE_MOCK` 环境变量即可真实调用。"},
                    {"change": "加上系统级指令约束输出", "how": "传入 `instructions='请用一句不超过20字的中文回答'` 来控制回复风格。"}
                ],
                "limits": "目前主要受 OpenAI 官方云端支持，本机 Ollama 或部分兼容代理网关可能报 404；跨平台部署时仍建议保留 Chat Completions 兼容。"
            },
            "structured-json-object": {
                "title": "强制大模型输出规整的 JSON 数据，让程序可以直接读取字段",
                "goal": "大模型默认喜欢用自然语言聊天，但如果你想把结果存进数据库或渲染到界面，就需要它老老实实吐出 JSON 格式。本案例通过开启 `response_format=json_object`，让模型按要求输出天气 JSON，并用 Python 直接解析成字典。",
                "result_summary": "成功将模型输出解析为包含城市、天气等字段的 Python 字典（dict）。",
                "explain": [
                    {"target": "response_format={'type': 'json_object'}", "text": "告诉模型接口“本次回复只能是合法的 JSON 对象”，大幅降低它输出前后废话的概率。"},
                    {"target": "提示词里明确字段名", "text": "使用 json_object 模式时，必须在提示词中明确提及 JSON 字样并写出你期望的字段名，模型才会照做。"},
                    {"target": "花括号容错截取", "text": "考虑到部分本地小模型仍可能夹带 Markdown 代码块或思考文字，脚本做了首个 `{...}` 块提取，提升解析稳健性。"}
                ],
                "modify": [
                    {"change": "升级为严格字段约束（Structured Outputs）", "how": "如果使用支持严格模式的新模型，可把 `type` 改为 `json_schema` 并传入完整 Schema，连字段类型都不会错。"},
                    {"change": "改成提取简历或发票字段", "how": "修改提示词里要求的键名（如 `name`、`amount`、`date`），即可直接做信息抽取。"}
                ],
                "limits": "`json_object` 模式只保证语法是合法 JSON，不保证字段名 100% 严格符合预期；解析后仍建议用 Pydantic 做一次字段校验。"
            },
            "tools-function-calling": {
                "title": "给大模型配一个“查天气函数”：模型自动决定调用并整合答案",
                "goal": "大模型自己不知道今天的实时天气或你公司数据库里的订单。通过“函数调用（Function Calling）”，你可以把本地 Python 函数的说明书交给模型：第一轮模型决定该调哪个函数并填好参数，你的程序跑完函数把结果喂回去，第二轮模型再组织成自然语言回答用户。",
                "result_summary": "打印第一轮模型发出的工具调用指令（tool_calls）、本地函数执行结果，以及第二轮整合后的最终自然语言答复。",
                "explain": [
                    {"target": "tools 工具说明书", "text": "用 JSON Schema 格式告诉模型“你手头有个叫 `get_weather` 的工具，需要传入城市名”，模型自己决定要不要用它。"},
                    {"target": "两轮对话闭环", "text": "第一轮模型并不直接猜答案，而是返回调用请求；你的代码在本地真正执行函数后，再把结果塞回对话历史发第二次请求。"},
                    {"target": "role='tool' + tool_call_id", "text": "第二轮回填结果时必须带上对应的 `tool_call_id`，这样模型才知道这条结果对应刚才哪一次工具调用。"}
                ],
                "modify": [
                    {"change": "强制模型必须调用某个指定工具", "how": "在第一轮请求加上 `tool_choice={'type': 'function', 'function': {'name': 'get_weather'}}`。"},
                    {"change": "把假天气函数换成真实业务查询", "how": "把示例里的 `get_weather()` 换成查本地 SQLite 数据库或调真实天气 API 的代码即可落地。"}
                ],
                "limits": "部分体量较小的本地模型对工具调用支持不稳定，可能会直接口头编答案而不触发 `tool_calls`；脚本遇到这种情况会诚实打印 PARTIAL。"
            },
            "vision-describe-local-image": {
                "title": "把电脑里的本地图片发给大模型，让它用中文描述画面内容",
                "goal": "多模态大模型不仅能读文字，还能看图识物。由于云端模型无法直接读取你电脑硬盘上的文件路径，本案例把本地 PNG 图片转成 Base64 编码字符串（Data URL）嵌入消息里，让模型识别出画面主色并用中文回复。",
                "result_summary": "返回一句中文图片主色描述；如果当前连接的模型不支持看图，则会如实输出 PARTIAL 提示。",
                "explain": [
                    {"target": "Base64 Data URL 打包", "text": "把图片二进制字节编码成 `data:image/png;base64,...` 文本串，就可以像发普通文字一样把本地图片随 JSON 请求发给模型。"},
                    {"target": "图文混合 content 数组", "text": "用户消息的 `content` 从单个字符串变成列表，同时放进一个 `text`（提问）和一个 `image_url`（图片），模型就会结合提问看图作答。"},
                    {"target": "视觉能力降级提示", "text": "不是所有模型都能看图；脚本在遇到纯文本模型报错时会清晰标出 PARTIAL，方便排查是否选错了模型。"}
                ],
                "modify": [
                    {"change": "换成分析你自己的照片或截图", "how": "替换示例图片路径；如果是 JPG 图片，记得把前缀里的 `image/png` 改成 `image/jpeg`。"},
                    {"change": "让模型从截图里提取表格或文字", "how": "把 `text` 提问改成“请把这张截图里的账单金额和日期整理成 JSON”。"}
                ],
                "limits": "需要选用具备视觉能力的模型（如 gpt-4o-mini、qwen2.5vl 等）；超高分辨率大图会消耗较多图片 token，发送前建议先适当缩放。"
            }
        }
    },
    "model-api/anthropic": {
        "taxonomy": [
            {
                "id": "messages",
                "name": "基础对话、流式打字与角色设定",
                "description": "向 Claude 发送消息拿回回复、边生成边逐字显示，或用系统提示设定助手身份。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["basic", "基础问答"], ["stream", "边生成边显示"], ["system", "设定助手角色"]]
            },
            {
                "id": "tools",
                "name": "调用本地工具与提取结构化 JSON",
                "description": "让 Claude 按需调用你定义的外部工具，或按约定输出可被程序解析的 JSON 数据。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["tools", "工具调用（Tool Use）"], ["json", "输出结构化 JSON"]]
            },
            {
                "id": "vision",
                "name": "识别本地图片内容",
                "description": "把本地图片编码后发给 Claude，让它结合文字问题看图回答。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [["image", "图片问答"]]
            },
            {
                "id": "reliability",
                "name": "统计字数消耗（Token 用量）",
                "description": "读取每次请求消耗的输入与输出 token 数量，用于成本核算与限额监控。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["usage", "Token 用量统计"]]
            },
            {
                "id": "common",
                "name": "客户端连接与模拟切换",
                "description": "根据环境变量自动决定连 Anthropic 官方 API 还是跑本地离线模拟。",
                "color": "slate",
                "kind": "common",
                "groups": [["client", "客户端连接配置"]]
            }
        ],
        "cases": {
            "client-env-resolve": {
                "title": "自动检测 Anthropic 密钥：有密钥连云端，无密钥切离线模拟",
                "goal": "在本地开发或跑自动化测试时，你不一定随时有付费 API Key。本案例根据 `ANTHROPIC_API_KEY` 环境变量自动切换模式：有密钥就连接官方 Claude 服务，没密钥则自动启用离线模拟客户端，让示例代码零门槛跑通。",
                "result_summary": "打印当前生效的运行模式（external 或 mock）与默认模型名称。",
                "explain": [
                    {"target": "Anthropic() 官方客户端", "text": "Anthropic Python SDK 的主入口，会自动从环境变量 `ANTHROPIC_API_KEY` 读取身份凭证。"},
                    {"target": "双模式自动回退", "text": "检测到未配置密钥（或显式开启强制模拟）时切换为本地 Mock，避免新手一运行就卡在鉴权报错。"},
                    {"target": "ANTHROPIC_MODEL 覆盖", "text": "允许通过环境变量随时切换 Claude 模型版本（如 Sonnet / Haiku），无需修改代码文件。"}
                ],
                "modify": [
                    {"change": "强制走离线模拟不花 API 费用", "how": "在命令行运行前设置 `export ANTHROPIC_FORCE_MOCK=1`。"},
                    {"change": "接入真实 Claude 云端接口", "how": "配置 `export ANTHROPIC_API_KEY=sk-ant-...` 后直接运行，脚本会自动切换为 external 模式。"}
                ],
                "limits": "本机默认未配置密钥时会走离线模拟，仅用于验证 SDK 调用方式，不产生真实大模型推理。"
            },
            "json-in-text-response": {
                "title": "让 Claude 按指定格式输出 JSON，并自动提取解析为字典",
                "goal": "当你需要从模型回复里提取结构化字段交给下游程序处理时，纯自然语言很难切分。本案例通过提示词约束 Claude 输出纯 JSON 文本，再用代码从回复中精准截取出 JSON 并解析为 Python 字典。",
                "result_summary": "从助手回复文本中成功截取出合法 JSON，并解析成可直接按键取值的字典对象。",
                "explain": [
                    {"target": "提示词格式约束", "text": "在问题里明确要求“只返回合法 JSON 且不要加多余说明”，是最轻量的结构化输出方式。"},
                    {"target": "首尾花括号截取", "text": "即使模型偶尔在 JSON 前后加上了“好的，结果如下：”或代码块标记，截取 `{...}` 区间也能稳健解析。"},
                    {"target": "json.loads() 校验", "text": "真正用标准库把文本转成字典，只有解析不报错才算拿到合格的结构化结果。"}
                ],
                "modify": [
                    {"change": "需要更严格的字段类型保证", "how": "在生产环境建议改用 Claude 的 Tool Use（定义一个专门的 `submit_result` 工具），利用 `input_schema` 强制约束结构。"},
                    {"change": "预填助手开头加速 JSON 输出", "how": "在 `messages` 末尾追加一条 `{'role': 'assistant', 'content': '{'}`，引导模型直接续写 JSON 内容。"}
                ],
                "limits": "仅靠提示词约束在复杂嵌套结构下偶有格式偏差；核心生产链路推荐配合 Tool Use 或结构化输出能力。"
            },
            "messages-create-basic": {
                "title": "向 Claude 发送一条消息，获取完整文本回复",
                "goal": "演示 Anthropic SDK 最核心的单轮对话调用：把用户问题放进 `messages` 列表，指定最多生成的字数上限 `max_tokens`，然后从返回的内容块里取出助手的文字答复。",
                "result_summary": "成功拿到非空的助手文本回复并打印输出。",
                "explain": [
                    {"target": "client.messages.create", "text": "Claude 的主力对话接口，接收模型名、最大输出长度 `max_tokens` 以及包含角色的 `messages` 列表。"},
                    {"target": "max_tokens 必填项", "text": "与 OpenAI 不同，Anthropic 要求每次调用都必须显式传入 `max_tokens`，防止单次请求失控超支。"},
                    {"target": "content 内容块列表", "text": "Claude 的回复不是单一字符串，而是由多个内容块（文本块、工具调用块等）组成的列表，纯文字回答通常读取第一个文本块的 `.text`。"}
                ],
                "modify": [
                    {"change": "切换不同档位的 Claude 模型", "how": "设置环境变量 `ANTHROPIC_MODEL`（如更快的 Haiku 或更强的 Sonnet）。"},
                    {"change": "变成多轮连续对话", "how": "把上一轮的助手回复以 `role='assistant'` 追加到 `messages` 列表，再接着追加新的 `role='user'` 提问。"}
                ],
                "limits": "`max_tokens` 设得太小会导致回复在半句话被截断，可以通过检查 `stop_reason == 'max_tokens'` 来判断是否被截断。"
            },
            "messages-stream-text": {
                "title": "流式接收 Claude 回复：边生成边拼接文字",
                "goal": "生成长文章或长代码时，等待整段回复写完会显得卡顿。本案例用 `messages.stream` 上下文管理器建立流式连接，一边收到新文字碎片一边即时输出并拼接成完整文本。",
                "result_summary": "流式迭代器逐块吐出增量文本，最终拼接得到非空的完整回复。",
                "explain": [
                    {"target": "with client.messages.stream(...) as stream", "text": "使用 `with` 上下文管理器开启流式请求，代码块结束时会自动安全关闭底层网络连接。"},
                    {"target": "stream.text_stream", "text": "SDK 帮你过滤掉了复杂的底层事件包，直接提供“纯文字增量”迭代器，循环读取就能做出打字机效果。"},
                    {"target": "增量收集与汇总", "text": "边打印边把片段存进列表，循环结束后 `''.join()` 就能拿到完整回复，方便落库或记日志。"}
                ],
                "modify": [
                    {"change": "监听更细粒度的流式事件（如工具调用）", "how": "直接迭代 `for event in stream:` 而不是 `text_stream`，就能分别处理文本增量、思考块和结束事件。"},
                    {"change": "流结束后读取完整消息与用量", "how": "在 `with` 块末尾调用 `stream.get_final_message()` 即可拿到包含 `usage` 的完整消息对象。"}
                ],
                "limits": "离线模拟模式下会用本地模拟事件替代真实 SSE 网络流，实际延迟和首字响应速度需在接入真实 API 后实测。"
            },
            "system-prompt-message": {
                "title": "用 system 参数给 Claude 设定专属角色和回答规矩",
                "goal": "如果你想让 Claude 固定扮演“客服专员”“代码审查员”或“只用三点回答的编辑”，不需要在每次用户提问里反复提醒。Anthropic 提供了独立的顶层 `system` 参数来专门放置全局人设和规则。",
                "result_summary": "成功带着系统角色指令完成对话并返回符合格式的文本。",
                "explain": [
                    {"target": "顶层 system 参数", "text": "不同于 OpenAI 把系统消息混在 `messages` 列表里，Anthropic 把 `system` 设计成独立顶层参数，与用户对话清晰隔离。"},
                    {"target": "角色与边界约束", "text": "把语气要求、禁止事项和输出模板写在 `system` 中，模型会把它当成最高优先级的行为准则。"},
                    {"target": "与用户输入解耦", "text": "这样用户发来的内容只放进 `messages`，能有效降低用户提示词意外冲淡系统规则的风险。"}
                ],
                "modify": [
                    {"change": "对超长固定背景资料开启提示词缓存", "how": "把 `system` 从纯字符串改成内容块列表，并在大段参考资料块上加 `cache_control={'type': 'ephemeral'}` 以节省重复费用。"},
                    {"change": "快速切换业务人设", "how": "把不同的 `system` 模板存成独立文本文件，按业务场景动态读取传入。"}
                ],
                "limits": "本地模拟模式仅验证参数结构能正确传入 SDK，不会真正检验模型是否服从了你的角色约束。"
            },
            "tool-use-weather": {
                "title": "给 Claude 挂载天气查询工具，让模型按需发起工具调用",
                "goal": "想让 Claude 具备查实时数据或操作外部系统的能力，就要用到工具调用（Tool Use）。本案例把 `get_weather` 函数的用途和参数格式声明给 Claude，观察它在需要查天气时返回一个结构化的 `tool_use` 指令块。",
                "result_summary": "在模拟模式下稳定返回 `tool_use` 工具调用块（含工具名与城市参数）；真实模型会根据问题决定调用工具或直接回答。",
                "explain": [
                    {"target": "tools 与 input_schema", "text": "每个工具都需要写明 `name`（名字）、`description`（什么时候该用它）和 `input_schema`（JSON Schema 参数规范）。"},
                    {"target": "tool_use 内容块", "text": "当模型决定调工具时，回复里的 `content` 会包含一个 `type='tool_use'` 的块，里面写好了它填好的参数字典 `input`。"},
                    {"target": "人工/程序接管执行", "text": "模型本身不会直接联网执行你的函数，而是把参数交给你，由你的程序安全跑完后再把结果以 `tool_result` 传回。"}
                ],
                "modify": [
                    {"change": "给助手同时配备多个业务工具", "how": "在 `tools` 列表里继续追加查订单、发邮件等工具定义，模型会自己挑最合适的一个。"},
                    {"change": "强制要求模型必须使用工具", "how": "传入 `tool_choice={'type': 'any'}` 或指定某个工具名，防止模型偷懒直接口头回答。"}
                ],
                "limits": "在未设置 `tool_choice` 时，真实模型如果觉得自己靠常识就能回答，可能会跳过工具直接回复文字。"
            },
            "usage-tokens": {
                "title": "读取每次对话消耗的输入与输出 Token 数，方便核算成本",
                "goal": "大模型 API 通常按输入字数和输出字数分开计费。本案例演示如何从 Claude 的响应对象里提取 `input_tokens` 和 `output_tokens`，帮你实时掌握单次请求开销、做好预算报警。",
                "result_summary": "成功读取非负整数的 `input_tokens`（输入消耗）与 `output_tokens`（输出消耗）计数。",
                "explain": [
                    {"target": "message.usage", "text": "每次 `messages.create` 返回的响应对象都自带 `usage` 字段，记录本次请求的精确账单计量。"},
                    {"target": "input_tokens 与 output_tokens", "text": "输入（包含系统提示、历史对话和当前问题）和输出（模型新生成的字）单价通常不同，分开记录才能精确算账。"},
                    {"target": "可观测性基础", "text": "把每次调用的 usage 记入日志，能很快发现哪条提示词太啰嗦或哪个接口在偷偷烧钱。"}
                ],
                "modify": [
                    {"change": "统计一整轮会话的累计花费", "how": "在多轮循环中累加每轮的 `input_tokens` 和 `output_tokens`，乘以对应模型的百万 token 单价即可估算费用。"},
                    {"change": "监控缓存命中率", "how": "开启 Prompt Caching 后，还可以读取 `usage` 里的缓存读写字段确认省了多少输入 token。"}
                ],
                "limits": "离线模拟模式下返回的是固定示例数值，真实精确计量以接入官方 API 后的返回值为准。"
            },
            "vision-local-image": {
                "title": "把本地图片转成 Base64 发给 Claude，实现看图问答",
                "goal": "想让 Claude 帮你看懂报错截图、图表或设计稿，就需要把本地图片作为图像内容块塞进消息里。本案例读取一张 1×1 的 PNG 示例图，按 Anthropic 的要求编码为 Base64 并配合文字提问发送。",
                "result_summary": "成功发送图文混合消息并拿到模型的文字回复。",
                "explain": [
                    {"target": "image 内容块", "text": "在 `messages` 的 `content` 列表里放入 `type='image'` 的字典，与 `type='text'` 的问题并排传给模型。"},
                    {"target": "source={'type': 'base64', ...}", "text": "Anthropic 要求把图片字节先做 Base64 文本编码，并显式标明 `media_type`（如 `image/png`）。"},
                    {"target": "多图同传能力", "text": "因为 `content` 是列表结构，你可以在同一条消息里放多张图片，让模型对比两张截图的差异。"}
                ],
                "modify": [
                    {"change": "改为发送 JPG 或 WebP 图片", "how": "把 `media_type` 改成 `image/jpeg` 或 `image/webp`，并读取对应图片文件的二进制字节。"},
                    {"change": "把图片放前面、问题放后面", "how": "Anthropic 官方推荐在图文问答时把图片块放在文字问题前面，效果通常更稳。"}
                ],
                "limits": "真实识别需要支持视觉的 Claude 模型权限，且单张图片有体积与像素上限，超大图发前应先压缩。"
            }
        }
    },
    "model-api/google-genai": {
        "taxonomy": [
            {
                "id": "generate",
                "name": "文本生成、流式打字与角色指令",
                "description": "用新版 google-genai SDK 向 Gemini 提问、实时流式接收回复，或设定系统指令。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["basic", "基础问答"], ["stream", "边生成边显示"], ["system", "设定系统指令"]]
            },
            {
                "id": "config",
                "name": "调节生成参数与强制 JSON 输出",
                "description": "通过配置对象调整回答随机度与字数上限，或要求服务端直接返回规范 JSON。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["config", "温度与长度配置"], ["json", "强制输出 JSON"]]
            },
            {
                "id": "tools",
                "name": "让模型调用本地函数",
                "description": "声明可供 Gemini 调用的外部工具函数，让模型按需填参触发查询。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["function", "函数调用（Function Calling）"]]
            },
            {
                "id": "multimodal",
                "name": "直接传本地图片字节看图",
                "description": "把本地图片二进制数据直接封装成 Part 发给 Gemini 做多模态理解。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [["image", "图片识别"]]
            },
            {
                "id": "common",
                "name": "客户端连接与模拟切换",
                "description": "自动识别 Gemini API Key 或切换为离线模拟模式运行。",
                "color": "slate",
                "kind": "common",
                "groups": [["client", "客户端连接配置"]]
            }
        ],
        "cases": {
            "client-env-resolve": {
                "title": "自动识别 Gemini API Key：配置了连云端，未配置走离线模拟",
                "goal": "Google 已将 Python SDK 统一升级为全新的 `google-genai`。本案例演示如何按环境变量（`GEMINI_API_KEY` 或 `GOOGLE_API_KEY`）自动初始化客户端，在没有密钥时平滑降级到离线模拟模式，方便零成本学习 SDK 写法。",
                "result_summary": "打印当前生效的连接模式（external 或 mock）以及选用的 Gemini 模型名。",
                "explain": [
                    {"target": "genai.Client()", "text": "新版 `google-genai` SDK 的统一入口（取代旧版 `google-generativeai`），一套代码即可对接 Gemini Developer API 与 Vertex AI。"},
                    {"target": "双环境变量兼容", "text": "同时检查 `GEMINI_API_KEY` 和 `GOOGLE_API_KEY`，无论你按哪份文档配的密钥都能自动识别。"},
                    {"target": "零密钥降级 Mock", "text": "未检测到密钥时自动切到离线模拟模式，确保所有示例脚本开箱即跑不报错。"}
                ],
                "modify": [
                    {"change": "强制使用离线模拟进行测试", "how": "在终端设置 `export GOOGLE_GENAI_FORCE_MOCK=1`，避免测试脚本消耗云端配额。"},
                    {"change": "切到真实 Gemini API 运行", "how": "在 Google AI Studio 申请密钥后设置 `export GEMINI_API_KEY=...` 即可。"}
                ],
                "limits": "本机默认没有密钥时会走离线模拟，仅验证 SDK 参数和调用结构，不代表真实模型的输出效果。"
            },
            "function-call-weather": {
                "title": "给 Gemini 声明天气查询工具，让模型按需发出函数调用请求",
                "goal": "要让 Gemini 查实时天气、库存或公司内部数据，需要把你的函数规格以“工具声明”的形式告诉它。本案例注册了一个 `get_weather` 函数声明，演示模型在遇到天气提问时如何返回结构化的 `function_call` 请求。",
                "result_summary": "在模拟模式下返回包含函数名与城市参数的 `function_call`；真实调用时模型会按需决定调用工具或直接回答。",
                "explain": [
                    {"target": "FunctionDeclaration", "text": "用结构化的名称、用途说明和参数定义（JSON Schema）把本地函数“介绍”给 Gemini。"},
                    {"target": "Tool(function_declarations=[...])", "text": "把一个或多个函数声明打包成工具箱对象，通过 `config` 挂载到本次生成请求里。"},
                    {"target": "读取 function_call 结果", "text": "模型决定调工具时会把函数名和填好的参数放进响应中，由你的 Python 代码实际执行后再把结果喂回下一轮。"}
                ],
                "modify": [
                    {"change": "同时注册多个业务函数", "how": "在 `function_declarations` 列表里追加更多函数声明（如查汇率、查日程），模型会自动挑选。"},
                    {"change": "直接传 Python 函数省去手写 Schema", "how": "新版 `google-genai` 也支持把带类型注解和文档字符串的普通 Python 函数直接放进 `tools=[get_weather]`。"}
                ],
                "limits": "未强制指定工具模式时，真实模型遇到常识性问题可能会跳过工具直接回答；如需强制调用可在配置里开启 `FunctionCallingConfig(mode='ANY')`。"
            },
            "generate-content-basic": {
                "title": "用新版 google-genai 发送一条提问，直接拿回 Gemini 文本回复",
                "goal": "这是调用 Gemini 最简单直接的方式：指定模型名和提示词，调用 `models.generate_content`，一行代码从 `response.text` 里拿回中文问候回复。",
                "result_summary": "返回非空的中文问候文本并打印输出。",
                "explain": [
                    {"target": "client.models.generate_content", "text": "新版 SDK 的核心生成方法，既支持纯文本提问，也支持传图文、音频等多模态内容。"},
                    {"target": "model 与 contents 参数", "text": "`model` 指定用哪款 Gemini（如 gemini-2.5-flash），`contents` 可以直接传一句字符串，无需手写复杂的角色字典。"},
                    {"target": "response.text", "text": "SDK 提供的便捷属性，自动把回复里的文本片段拼好直接返回给你。"}
                ],
                "modify": [
                    {"change": "切换更强或更快的 Gemini 模型", "how": "通过环境变量 `GOOGLE_GENAI_MODEL` 指定目标模型名（例如轻量快速版或深度推理版）。"},
                    {"change": "改用多轮对话保持上下文", "how": "把 `models.generate_content` 换成 `client.chats.create(model=...)`，再用 `chat.send_message(...)` 连续追问。"}
                ],
                "limits": "具体可用的模型代号会随 Google 产品线迭代更新，建议通过环境变量配置模型名而不是写死在业务代码里。"
            },
            "generate-content-stream": {
                "title": "流式接收 Gemini 生成内容，边吐字边显示不卡顿",
                "goal": "当 Gemini 需要写一段较长的分析或代码时，用流式接口 `generate_content_stream` 可以第一时间看到开头几个字，不必对着空白屏幕干等整段生成结束。",
                "result_summary": "逐块收到非空的增量文本碎片，最终拼接为完整的回复字符串。",
                "explain": [
                    {"target": "models.generate_content_stream", "text": "与 `generate_content` 参数几乎完全一致，但返回的是一个实时推送数据块的迭代器。"},
                    {"target": "chunk.text", "text": "每个返回块里的 `.text` 代表这一刻新生成的增量文字，循环中实时打印即可做出打字机体验。"},
                    {"target": "空块防御判断", "text": "部分收尾块或元数据包里的 `chunk.text` 可能为空，拼接前做个判空处理更稳妥。"}
                ],
                "modify": [
                    {"change": "在终端实时滚动显示生成过程", "how": "在循环里写 `print(chunk.text, end='', flush=True)`，就能看到文字一字一字蹦出来。"},
                    {"change": "记录首字延迟（TTFT）", "how": "在发请求前记下时间戳，在收到第一个非空 chunk 时算时间差，就能衡量用户体验响应速度。"}
                ],
                "limits": "安全评级、完整用量统计（usage_metadata）等汇总信息通常要到最后一个数据块才会齐备。"
            },
            "image-bytes-describe": {
                "title": "把本地图片二进制字节直接喂给 Gemini，让它看图描述",
                "goal": "Gemini 原生支持多模态理解，且新版 SDK 不需要你手动做 Base64 拼串。本案例把本地 1×1 PNG 图片的原始字节用 `Part.from_bytes` 封装后，连同提问一起发给模型完成看图回答。",
                "result_summary": "成功将本地图片字节与文字问题组合提交，并返回模型的描述文本。",
                "explain": [
                    {"target": "types.Part.from_bytes", "text": "直接接收图片的原始二进制字节（`bytes`）和类型说明（`mime_type`），省去手动 Base64 编码的麻烦。"},
                    {"target": "contents 混合列表", "text": "只要把图片 Part 和文字提问放进同一个 `contents=[img_part, '描述这张图']` 列表，Gemini 就会同时理解图和文。"},
                    {"target": "离线模式说明", "text": "无密钥时模拟模式会走纯文本占位路径来验证调用流程，真实看图效果需配置密钥后调用。"}
                ],
                "modify": [
                    {"change": "换成识别本地 JPG 照片或 PDF 文件", "how": "读取目标文件字节，并把 `mime_type` 改成 `'image/jpeg'` 或 `'application/pdf'`（Gemini 原生支持读 PDF）。"},
                    {"change": "上传几十 MB 的大视频或长音频", "how": "超过几 MB 的大媒体文件不要用 `from_bytes` 内联传，改用 `client.files.upload()` 先上传再引用。"}
                ],
                "limits": "离线模拟模式不会真的分析图片像素；内联字节方式适合中小体积图片，大文件应走 Files API。"
            },
            "json-mime-response": {
                "title": "在服务端直接限定返回类型，让 Gemini 稳定输出纯 JSON",
                "goal": "如果只想让模型吐出机器可读的 JSON 数据，光靠口头叮嘱有时会夹杂 Markdown 反引号或解释废话。本案例通过配置 `response_mime_type='application/json'`，从服务端解码层面强制模型输出合法 JSON。",
                "result_summary": "返回纯 JSON 字符串，可直接通过 `json.loads()` 无错解析成 Python 对象。",
                "explain": [
                    {"target": "response_mime_type='application/json'", "text": "在 `GenerateContentConfig` 里声明期望的输出媒体类型，让 Gemini 服务端直接约束生成合法 JSON 语法。"},
                    {"target": "免去繁琐的正则清洗", "text": "相比普通纯文本输出，返回结果通常不再包裹 Markdown 代码块，拿到 `response.text` 就能直接 `json.loads()`。"},
                    {"target": "可进一步升级为 Schema 强约束", "text": "若还想锁死每个字段名和数据类型，只需在同一配置里补上 `response_schema`。"}
                ],
                "modify": [
                    {"change": "结合 Pydantic 锁死字段结构", "how": "在 `GenerateContentConfig` 里传入 `response_schema=YourPydanticModel`，输出将严格遵守模型定义的每个字段。"},
                    {"change": "让模型返回 JSON 数组（批量提取）", "how": "在提示词或 `response_schema` 中声明 `list[Item]`，一次提取多条结构化记录。"}
                ],
                "limits": "需选用支持结构化 JSON 输出的 Gemini 模型版本；即使语法合法，业务字段的语义准确性仍建议做后续校验。"
            },
            "system-instruction-config": {
                "title": "用 system_instruction 给 Gemini 固定人设与输出规范",
                "goal": "做垂直领域的 AI 助手（比如翻译官、客服或代码解释器）时，需要一套贯穿全程的“总规矩”。本案例通过 `GenerateContentConfig.system_instruction` 设定系统指令，把全局规则和用户的每次临时提问清晰分开。",
                "result_summary": "带着系统指令成功完成一次生成并返回助手回复文本。",
                "explain": [
                    {"target": "GenerateContentConfig(system_instruction=...)", "text": "新版 SDK 把所有高级控制项都收拢进 `GenerateContentConfig`，系统指令也在这里统一配置。"},
                    {"target": "规则与提问分离", "text": "系统指令负责定调（语气、格式、禁用词），`contents` 只放当前要处理的材料，代码更整洁也更易维护。"},
                    {"target": "支持多段复杂指令", "text": "除了单句字符串，`system_instruction` 也可以传多段长文本或少样本示例，精细塑造输出风格。"}
                ],
                "modify": [
                    {"change": "放入完整的输出模板与反例", "how": "用三引号多行字符串把角色定位、输出格式和禁止事项一并写入 `system_instruction`。"},
                    {"change": "组合温度参数一起生效", "how": "在同一个 `GenerateContentConfig` 里同时传入 `system_instruction` 和 `temperature=0.2`，让回答既守规矩又稳定。"}
                ],
                "limits": "离线模拟模式只检验配置参数传递正确，不会真实评估模型对系统指令的遵从程度。"
            },
            "temperature-config": {
                "title": "调节 temperature 和字数上限，控制 Gemini 的创意度与回复长度",
                "goal": "写广告文案时你希望模型脑洞大开，但做数据提取或写代码时你希望它稳重一致。本案例演示如何用 `GenerateContentConfig` 调节温度（temperature，控制随机性）和 `max_output_tokens`（限制最长输出字数）。",
                "result_summary": "带着自定义采样参数完成调用并成功返回文本。",
                "explain": [
                    {"target": "GenerateContentConfig", "text": "统一管理所有生成超参数的配置对象，让接口签名保持清爽，且有完整的类型提示防拼错。"},
                    {"target": "temperature（温度）", "text": "控制回答的“发散程度”：数值越低（如 0.0–0.2）越严谨稳定，越适合提取和代码；数值越高（如 0.8–1.2）越有创意。"},
                    {"target": "max_output_tokens", "text": "给单次回复画一条长度红线，既能防止意外长输出拖慢速度，也能有效控制单次调用成本。"}
                ],
                "modify": [
                    {"change": "配合 top_p 进一步收紧候选词范围", "how": "在配置里加上 `top_p=0.9`，只从累计概率前 90% 的高置信词里采样。"},
                    {"change": "设置停止词让模型写到指定标记就停", "how": "传入 `stop_sequences=['---END---']`，模型一旦生成该标记会立刻收尾。"}
                ],
                "limits": "不同 Gemini 型号允许的 `temperature` 范围和最大输出 token 上限略有差异；深度思考模型还会把思考过程计入输出配额。"
            }
        }
    },
    "model-api/ollama": {
        "taxonomy": [
            {
                "id": "models",
                "name": "查看与下载本机模型",
                "description": "查看电脑里已经装了哪些离线大模型、占多少硬盘，以及按需拉取新模型。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["list", "查看已装模型"], ["pull", "下载与查看模型信息"]]
            },
            {
                "id": "chat",
                "name": "本地离线对话与生成控制",
                "description": "不花一分钱 API 费，在自己电脑上做多轮对话、单次补全、流式打字和温度调节。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["messages", "多轮对话（Chat）"], ["generate", "单次文本补全"], ["stream", "边生成边显示"], ["options", "调节随机度（温度）"]]
            },
            {
                "id": "embeddings",
                "name": "本机免费生成语义向量",
                "description": "用本地嵌入模型把文字转成数字向量，搭建完全离线、隐私不出本机的知识库检索。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["basic", "生成文本向量"]]
            },
            {
                "id": "compat",
                "name": "用 OpenAI 的代码直接连本机 Ollama",
                "description": "几乎不改业务代码，只需把请求地址换成本机 Ollama 的 `/v1` 兼容入口就能离线跑。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [["openai", "OpenAI 兼容接口"]]
            },
            {
                "id": "common",
                "name": "服务健康检查",
                "description": "快速确认本机 Ollama 后台服务有没有启动，以及至少有一个可用模型。",
                "color": "slate",
                "kind": "common",
                "groups": [["health", "服务连通性检查"]]
            }
        ],
        "cases": {
            "chat-messages-basic": {
                "title": "向本机 Ollama 发一条对话消息，直接拿到中文简短回答",
                "goal": "把大模型跑在自己电脑上最大的好处是免费、断网可用且数据不外泄。本案例直接调用 Ollama 原生 `/api/chat` 接口发一条中文提问，并显式关闭深度思考模式（`think=false`），让你干脆利落地拿到最终答复。",
                "result_summary": "本机模型成功返回非空的中文短句回复。",
                "explain": [
                    {"target": "POST /api/chat", "text": "Ollama 的原生多轮对话接口，接收和 OpenAI 类似的 `messages` 列表，返回里直接包含 `message.content`。"},
                    {"target": "think=false 开关", "text": "像 Qwen3、DeepSeek-R1 这类思考模型默认会先输出一大段内心独白；原生接口传 `think=false` 可跳过思考，直接拿简洁正答且速度快得多。"},
                    {"target": "完全离线本地推理", "text": "所有计算都在你本机 CPU/GPU 完成，不需要注册账号或配置 API Key。"}
                ],
                "modify": [
                    {"change": "改成多轮连续对话", "how": "在 `messages` 列表里交替追加上一轮的 `assistant` 回复和新的 `user` 提问即可。"},
                    {"change": "开启思考过程查看模型怎么推理", "how": "把 `think` 改成 `true`，并额外打印返回体里的 `message.thinking` 字段。"}
                ],
                "limits": "`think` 开关是 Ollama 原生接口特性，通过 OpenAI 兼容层（`/v1`）调用时支持情况可能不同，且仅对具备思考能力的模型生效。"
            },
            "chat-stream-tokens": {
                "title": "本机流式对话：一边生成一边拼接文字，不等整段写完",
                "goal": "本地电脑推理速度通常比云端慢一些，如果等全部写完再打印，终端会卡住好几秒像死机一样。本案例开启 `stream=true`，逐行读取 Ollama 推送的 NDJSON（每行一条独立 JSON）数据包，实现实时显示与完整拼接。",
                "result_summary": "逐行接收增量片段并汇总得到非空的完整回复文本。",
                "explain": [
                    {"target": "stream=true 与 NDJSON", "text": "开启流式后，Ollama 不会返回一个大 JSON，而是每生成一个词就发一行小 JSON，逐行解析即可实时显示。"},
                    {"target": "message.content 增量片段", "text": "每一行里只包含新吐出的几个字，边打印边收集到列表里，最后拼成完整句子。"},
                    {"target": "done=true 结束信号", "text": "当某一行出现 `done: true` 时表示回答完毕，这一行通常还附带了生成耗时、每秒生成 token 数等性能指标。"}
                ],
                "modify": [
                    {"change": "打印本机推理速度（tokens/秒）", "how": "在 `done=true` 那一行读取 `eval_count` 和 `eval_duration`（纳秒），相除即可算出本机跑模型有多快。"},
                    {"change": "给慢速大模型调大读取超时", "how": "把 HTTP 客户端的 `timeout` 调大到 120 秒以上，避免首次把模型加载进内存时触发超时。"}
                ],
                "limits": "首次调用某个尚未常驻内存的大模型时，会有几秒到十几秒的模型加载预热延迟，需合理设置请求超时时间。"
            },
            "embeddings-vectors": {
                "title": "在本机离线把文字转成数字向量，零费用搭建语义搜索基础",
                "goal": "做本地文档问答（RAG）时，把几千段公司机密文档发去云端算向量既花钱又有隐私顾虑。本案例调用本机 Ollama 的 `/api/embed` 接口，用本地嵌入模型一次性把多条文本转成语义向量并检查维度。",
                "result_summary": "成功返回两条等长的浮点数向量，并打印向量维度（如 768 或 1024 维）。",
                "explain": [
                    {"target": "POST /api/embed", "text": "Ollama 新版批量嵌入接口（取代旧版单条 `/api/embeddings`），`input` 可以直接传字符串列表一次算完多句话。"},
                    {"target": "embeddings 二维数组", "text": "返回的每一条向量都是一串固定长度的小数，语义越接近的句子，向量之间的夹角越小。"},
                    {"target": "隐私不出本机", "text": "整套向量化过程 100% 在本地运行，非常适合个人笔记库或内网文档检索。"}
                ],
                "modify": [
                    {"change": "切换中英文通用能力更强的嵌入模型", "how": "先执行 `ollama pull bge-m3`，再设置 `export OLLAMA_EMBED_MODEL=bge-m3`。"},
                    {"change": "接上向量数据库持久化存储", "how": "把算出来的 `embeddings` 列表直接写入 Chroma、Qdrant 或 SQLite，就能反复检索不用重算。"}
                ],
                "limits": "普通聊天模型一般不能当嵌入模型用，必须拉取专用的嵌入模型（如 `nomic-embed-text`、`bge-m3`）。"
            },
            "generate-prompt-basic": {
                "title": "单次文本补全：发一段指令直接拿翻译或改写结果",
                "goal": "如果你只是做“翻译一句话”“润色一段文字”这种一问一答的一次性任务，不需要维护多轮聊天历史，Ollama 的 `/api/generate` 接口比 `/api/chat` 更轻便直接。",
                "result_summary": "成功从 `response` 字段拿到英文翻译结果并打印输出。",
                "explain": [
                    {"target": "POST /api/generate", "text": "面向单次提示词补全的轻量接口：只传一个 `prompt` 字符串，省去组装 `messages` 角色列表的步骤。"},
                    {"target": "response 字段", "text": "生成结果直接放在顶层 `response` 字符串里，取值比 chat 接口更短。"},
                    {"target": "何时改用 /api/chat", "text": "一旦需要多轮追问、区分系统提示与历史对话，或者需要工具调用，就应该切回 `/api/chat`。"}
                ],
                "modify": [
                    {"change": "附加一段全局任务指令", "how": "在请求体里加上 `system='你是专业技术翻译，只输出译文不解释'`。"},
                    {"change": "要求直接返回 JSON 格式", "how": "在请求体里加上 `format='json'`，强制模型输出可解析的 JSON 字符串。"}
                ],
                "limits": "`/api/generate` 与 `/api/chat` 的消息模板封装方式不同，多轮对话场景强行拼长 `prompt` 容易丢失角色边界。"
            },
            "list-local-models": {
                "title": "列出电脑里已经下载好的全部 Ollama 模型与硬盘占用",
                "goal": "模型下多了容易忘记本机到底装了哪些型号、哪个占了十几个 G 的硬盘。本案例用 `ollama.list()` 一键拉出本机所有已安装模型的名字和体积，方便写脚本前自动选型或定期清理。",
                "result_summary": "打印本机已缓存的模型清单，包含每个模型的名称和占用体积。",
                "explain": [
                    {"target": "ollama.list()", "text": "官方 Python 包对 `/api/tags` 接口的封装，直接返回本机所有已拉取模型的结构化对象。"},
                    {"target": "模型名与体积（size）", "text": "每个条目都包含精确的模型标签（如 `qwen3.5:2b`）和字节数大小，换算成 GB 一目了然。"},
                    {"target": "脚本启动前自检", "text": "自动化脚本可以先查一遍列表，确认目标模型已就位再开始跑批，避免跑一半报错。"}
                ],
                "modify": [
                    {"change": "只筛选出本机已装的嵌入模型", "how": "遍历列表时按名称过滤：`[m for m in models if 'embed' in m.model or 'bge' in m.model]`。"},
                    {"change": "按占用体积从大到小排序找空间大户", "how": "用 `sorted(models, key=lambda m: m.size, reverse=True)` 排序打印，方便决定删掉哪个大文件。"}
                ],
                "limits": "只会列出已经下载到你当前机器本地缓存的模型，不会联网搜索 Ollama 官方仓库里的所有可用模型。"
            },
            "local-health-check": {
                "title": "一键检查本机 Ollama 服务有没有启动，并统计可用模型数",
                "goal": "跑本地 AI 脚本最常见的报错就是“忘了打开 Ollama 软件”或“还没下载任何模型”。本案例发一个极轻量的 `/api/tags` 探针请求，几毫秒内确认服务在线且至少有一个模型待命。",
                "result_summary": "打印当前连接的 Ollama 服务地址（host）和本机可用模型总数。",
                "explain": [
                    {"target": "GET /api/tags 探针", "text": "不需要真正触发模型推理就能立刻返回，是最快、零算力消耗的服务存活检测方式。"},
                    {"target": "检查模型数 > 0", "text": "光服务活着还不够，确认至少存在一个已下载模型，才能保证后续对话接口不会报 `model not found`。"},
                    {"target": "失败明确返回非零退出码", "text": "如果服务没启动或连不上，脚本会立刻以非零状态退出，方便 CI 或启动脚本及时拦截，绝不伪装成功。"}
                ],
                "modify": [
                    {"change": "检测局域网内另一台 GPU 服务器上的 Ollama", "how": "把环境变量 `OLLAMA_HOST` 设为目标机器的 IP 和 11434 端口后再运行。"},
                    {"change": "写进项目启动前检查脚本", "how": "在启动主程序前先跑这个健康检查，不通就直接友好提示用户去打开 Ollama。"}
                ],
                "limits": "服务未启动或防火墙拦截时会直接报错退出；本检查仅验证服务在线与模型存在，不代表显存一定足够同时加载该模型。"
            },
            "openai-compatible-chat": {
                "title": "用 OpenAI 官方代码库直接连本机 Ollama，几乎零改动切离线",
                "goal": "很多现有项目和开源框架都是按 OpenAI SDK 写的，如果你想把它们无缝切到本机免费的 Ollama 上跑，不需要重写代码。本案例演示只需把 `base_url` 指向本机的 `/v1`，就能直接用 OpenAI SDK 对话。",
                "result_summary": "通过 OpenAI SDK 成功调用本机模型，拿到非空的回复文本（兼容 content 与 reasoning 字段）。",
                "explain": [
                    {"target": "OpenAI(base_url='.../v1', api_key='ollama')", "text": "Ollama 内置了 OpenAI 兼容层，只要把地址改成本机 `/v1` 并填任意占位 `api_key`，就能让 SDK 直接连本机。"},
                    {"target": "生态无缝迁移", "text": "这意味着 LangChain、Instructor、LiteLLM 等上百个围绕 OpenAI 构建的工具，都能直接复用到本地离线模型。"},
                    {"target": "兼容思考模型字段", "text": "部分本地思考模型经兼容层返回时可能把内容放在 `reasoning` 里，脚本做了兼容兜底确保读得到文本。"}
                ],
                "modify": [
                    {"change": "同样开启流式打字输出", "how": "在 `chat.completions.create` 里加上 `stream=True` 并遍历 `chunk.choices[0].delta.content`。"},
                    {"change": "随时一键切回云端 OpenAI", "how": "把 `base_url`、`api_key` 和 `model` 抽成环境变量，改三行配置即可在本地免费版和云端旗舰版之间切换。"}
                ],
                "limits": "Ollama 的 `/v1` 兼容层覆盖了最常用的对话与嵌入接口，但并非 100% 实现 OpenAI 的所有新端点（如新版 Responses API）。"
            },
            "options-temperature": {
                "title": "调节本地模型的“温度”参数，直观对比严谨模式与发散模式",
                "goal": "想让本地模型做分类提取时每次结果稳如泰山，或者写创意文案时多点花样，关键都在 `options.temperature`。本案例用同一句话分别以温度 0（最严谨）和 1.2（更发散）各问一次，验证参数传递生效。",
                "result_summary": "两次调用均成功返回文本，分别对应低温严谨输出与高温发散输出。",
                "explain": [
                    {"target": "options 参数字典", "text": "Ollama 把所有底层推理控制项都收在 `options` 里，包括温度（temperature）、最大预测词数（num_predict）和随机种子（seed）。"},
                    {"target": "temperature=0 vs 1.2", "text": "温度为 0 时模型每次都挑概率最高的词，最稳定；调高到 1.2 时会大胆挑选次优词，措辞更有变化但也更容易跑偏。"},
                    {"target": "对比验证习惯", "text": "调参时固定同一个提问词，只改一个参数看输出差异，是摸清本地小模型脾气最快的方法。"}
                ],
                "modify": [
                    {"change": "锁定随机种子实现结果可复现", "how": "在 `options` 里加上 `'seed': 42`，在同模型同硬件下多次运行能得到高度一致的输出。"},
                    {"change": "扩大模型能记住的上下文窗口", "how": "在 `options` 里加上 `'num_ctx': 8192`（默认常为 2048 或 4096），避免长文档被静默截断。"}
                ],
                "limits": "面对非常简单或答案唯一的问题时，调高温度也不保证两次输出的字符串一定不同。"
            },
            "pull-model-dryrun": {
                "title": "智能拉取本地模型：已存在就直接看详情，缺失才下载",
                "goal": "在自动化部署脚本里，如果每次都盲目执行 `pull` 下载模型，不仅白等还浪费带宽。本案例演示稳妥的幂等做法：先检查模型在不在本地，已经装好了就直接用 `ollama.show` 查看模型配置，真没有才触发下载。",
                "result_summary": "目标模型已存在时秒速输出 `already_present` 及模型信息；若本机缺失则显示下载进度。",
                "explain": [
                    {"target": "先查后拉的幂等检查", "text": "比对本机模型列表，避免对已经存在的几 GB 模型重复发起无意义下载。"},
                    {"target": "ollama.show(model)", "text": "查看已安装模型的内部说明书（如参数规模、量化精度、默认模板和上下文长度），排查奇怪回复时非常有用。"},
                    {"target": "ollama.pull(..., stream=True)", "text": "真正需要下载时开启流式进度回调，可以实时看到下载百分比，避免终端长时间无响应。"}
                ],
                "modify": [
                    {"change": "主动拉取一个指定的新轻量模型", "how": "在终端设置 `export OLLAMA_PULL_MODEL=llama3.2:1b` 后运行脚本即可触发真实拉取。"},
                    {"change": "给团队新人写一键初始化脚本", "how": "把项目必需的对话模型和嵌入模型放进一个列表，循环执行“缺失即拉取”。"}
                ],
                "limits": "真实拉取一个新模型的耗时和所需硬盘空间取决于模型体积（从 1 GB 到几十 GB 不等）与你的网络带宽。"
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

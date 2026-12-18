#!/usr/bin/env python3
"""Wave 2B content upgrade: agent-workflows/langchain (33 cases)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "agent-workflows/langchain": {
        "taxonomy": [
            {
                "id": "agents",
                "name": "搭建会干活的 AI 助手（Agent 开发）",
                "description": "从零拉起能调工具的助手，给它加上多轮对话记忆、固定格式输出、人工审批刹车，以及直连本地数据库查订单。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["basic", "从零建助手与挂工具"],
                    ["dialogue", "多轮对话记住上下文"],
                    ["output", "强制返回结构化结果"],
                    ["controlled", "高风险动作人工审批"],
                    ["compose", "接数据库查真实业务"],
                ],
            },
            {
                "id": "rag",
                "name": "外挂知识库问答（RAG 与检索）",
                "description": "把本地文档变成 AI 能查的资料库：语义向量检索、精准关键词检索、两路混合融合、按需检索与防瞎编引用校验。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["basic", "基础知识库问答与引用校验"],
                    ["retrieve", "关键词精准召回（BM25）"],
                    ["advanced", "混合检索融合与按需检索"],
                ],
            },
            {
                "id": "extraction",
                "name": "文档读取与结构化信息提取",
                "description": "把本地 CSV 表格和 PDF 文件读进来，自动抽出联系人、给工单分类、提炼固定条数会议要点。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["extract", "抽取结构化字段"],
                    ["classify", "封闭标签自动分类"],
                    ["rewrite", "固定条数摘要提炼"],
                    ["loaders", "读取 CSV 与 PDF 文件"],
                ],
            },
            {
                "id": "data",
                "name": "用自然语言安全查询数据库",
                "description": "从最安全的固定参数查询起步，逐步进阶到受控枚举筛选，以及让 Agent 自己看表结构写只读 SQL。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["query", "固定 SQL 与工具封装"],
                    ["nl2sql", "自然语言转安全 SQL"],
                ],
            },
            {
                "id": "workflows",
                "name": "可控多步骤工作流编排（LangGraph）",
                "description": "当任务需要严格按步骤走、按条件分岔、多路并行、打回重写或中途暂停等人工审批时，用图结构精准编排。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["basics", "顺序步骤流水线"],
                    ["branch", "条件分流与节点跳转"],
                    ["parallel", "固定并行与动态分发"],
                    ["loops", "生成评审自动纠错循环"],
                    ["hitl", "暂停等待人工批准"],
                ],
            },
            {
                "id": "multimodal",
                "name": "看图说话（多模态图像理解）",
                "description": "用 LangChain 标准图片块把本地图片送给视觉大模型，跨厂商通用、不绑定单一接口写法。",
                "color": "lime",
                "kind": "outcome",
                "groups": [
                    ["vision", "本地图片送视觉模型理解"],
                ],
            },
            {
                "id": "common",
                "name": "模型连接、流式吐字与防超长裁剪",
                "description": "所有场景都会用到的基本功：配超时连模型、主链超时切备胎、流式打印并汇总全文，以及裁剪过长对话历史。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["models", "模型初始化、超时与切备胎"],
                    ["messages", "流式输出与对话历史裁剪"],
                ],
            },
        ],
        "cases": {
            "agent-hitl-refund": {
                "title": "退款工具执行前自动刹车：用人工审批中间件（HITL）等人类点头再放行",
                "goal": "让 AI 助手帮用户查单没风险，但如果它决定调用 `refund` 工具真退 500 块钱，直接执行太危险。本案例给 `create_agent` 挂上官方 `HumanInTheLoopMiddleware`（人工介入中间件）：只要模型一发起退款调用就自动暂停存档，等人工传入批准指令后才真正执行退款。",
                "result_summary": "第一次运行在发起退款时暂停并打印待审信息（此时退款记录仍为空）；传入 `Command(resume=...)` 批准后才真正写入 `A100/500` 退款记录并输出中文确认。",
                "explain": [
                    {"target": "HumanInTheLoopMiddleware（工具级审批闸门）", "text": "不用把整个 Agent 拆成复杂底层图，直接在 `create_agent(..., middleware=[...])` 里声明“哪个工具需要人工审批”，模型调用其他只读工具时照常自动跑，只有撞到退款工具才踩刹车。"},
                    {"target": "必须配合 checkpointer（存档器）与 thread_id", "text": "暂停后程序要把当前对话和待执行的工具参数存起来，等人工点批准时拿同一个 `thread_id` 恢复续跑，所以 `InMemorySaver`（或数据库存档器）必不可少。"},
                    {"target": "区分中间件审批 vs 裸 interrupt", "text": "在高层 `create_agent` 拦截敏感工具用 `HumanInTheLoopMiddleware` 最省事；如果是自己手写 LangGraph 自定义状态图，则直接在节点里调用 `interrupt()`。"},
                ],
                "modify": [
                    {"change": "测试人工“拒绝退款”并告诉模型原因", "how": "在恢复指令里把决策改成 `reject`（拒绝）并附上一句理由，模型收到拒绝反馈后会礼貌通知用户退款未获批准。"},
                    {"change": "人工在批准前把退款金额从 500 改成 300 再放行", "how": "中间件支持 `edit` 决策，允许人工修改即将执行的工具参数后再放行调用。"},
                ],
                "limits": "演示用 `InMemorySaver` 仅存在进程内存中，重启即丢；真实线上审批需换持久化数据库存档器，并要求底层模型支持稳定的工具调用（Tool Calling）。",
            },
            "agent-multi-turn-memory": {
                "title": "给 Agent 挂上会话记忆：同一聊天窗口（thread_id）跨两轮记住用户名字",
                "goal": "默认情况下，每次调用 `agent.invoke(...)` 都是失忆的全新对话。只要给 `create_agent` 传入一个 `checkpointer`（存档器）并在每次请求时带上同一个 `thread_id`（会话编号），助手就会自动记住前面聊过的话，而且不同用户的会话彼此完全隔离。",
                "result_summary": "同一会话第二轮提问时，助手准确叫出第一轮登记的“林沫”；换成另一个 `thread_id` 提问时则完全不知道这个名字。",
                "explain": [
                    {"target": "InMemorySaver() 自动保存每轮消息历史", "text": "每跑完一轮问答，存档器都会按 `thread_id` 把用户提问和助手回复存进状态快照，下一轮不用自己手动拼接长长的 `messages` 列表。"},
                    {"target": "config={'configurable': {'thread_id': 'user-1'}}", "text": "`thread_id` 相当于聊天室房间号：同一个房间的对话自动连续，换一个新 `thread_id` 就是一张白纸，互不串台。"},
                    {"target": "对照组验证隔离性", "text": "案例专门用另一个新 `thread_id` 发问做对照，直观确认记忆不会在不同用户之间泄露。"},
                ],
                "modify": [
                    {"change": "让对话记忆在程序重启后不丢失", "how": "把 `InMemorySaver()` 换成 `SqliteSaver` 或 `PostgresSaver`，对话记录就会持久化落盘到数据库里。"},
                    {"change": "聊了上百轮后防止历史记录塞爆模型上下文", "how": "配合 `trim_messages`（参见本库裁剪案例）或摘要中间件，只保留最近 N 轮对话。"},
                ],
                "limits": "`InMemorySaver` 重启程序即清空，且不会自动限制历史长度；参数量很小的本地模型在历史变长后偶尔也会遗忘早先提到的细节。",
            },
            "agent-sqlite-orders": {
                "title": "用自然语言问订单，让 Agent 自动调只读 SQLite 工具查库作答",
                "goal": "很多业务数据都躺在数据库里，但你并不想让大模型直接乱写自由 SQL（容易写错甚至误删表）。最稳妥的落地做法是：把高频查询写成固定的参数化 `@tool`（例如按客户名查订单），让 Agent 听懂人话、提取客户名去调工具，再把查到的结果整理成自然中文答复。",
                "result_summary": "用中文询问林沫的订单，Agent 自动调只读工具查库并准确回答出 `A100（shipped）` 和 `A102（delivered）`。",
                "explain": [
                    {"target": "把固定参数化 SQL 包装成 @tool", "text": "工具内部用 `?` 占位符执行写死的 `SELECT` 查询，模型只能传客户姓名参数、绝对不可能拼出 `DROP TABLE` 之类的破坏性语句，安全可控。"},
                    {"target": "sqlite3.connect(':memory:', check_same_thread=False)", "text": "LangGraph 的工具执行节点可能在后台线程池里运行工具函数；SQLite 默认禁止跨线程复用连接，加上 `check_same_thread=False`（或每次查询现开连接）才能避免线程报错。"},
                    {"target": "端到端闭环：人话 → 工具参数 → 真实库行 → 人话总结", "text": "模型既充当了“自然语言转查询参数”的前台，又充当了“把冰冷表格行翻译成客服话术”的整理员。"},
                ],
                "modify": [
                    {"change": "再增加一个“按订单号查物流详情”工具", "how": "用 `@tool` 再写一个 `get_order_detail(order_id: str)` 放进 `tools=[...]` 列表，助手就能同时应付按人名和按单号两种问法。"},
                    {"change": "连接真实的磁盘 `.db` 文件而不是内存库", "how": "把 `':memory:'` 换成真实数据库文件路径，并在只读场景下使用 `uri=True` 加 `?mode=ro` 从底层锁死只读权限。"},
                ],
                "limits": "本方案只覆盖你预先封装好的几种固定查询，无法回答任意开放式聚合分析（开放式分析见 `sql-agent-chinook`）；真实多线程生产库建议用连接池或 SQLAlchemy。",
            },
            "agent-structured-ticket": {
                "title": "客服 Agent 查完订单后，强制返回带字段校验的 Pydantic 工单对象",
                "goal": "有些场景里，Agent 不仅要自己调用工具查数据，最后还得把结果按严格格式吐给下游系统（比如直接写入工单库或渲染前端卡片），而不是一段自由发挥的散文。本案例在 `create_agent` 里配置 `response_format=ToolStrategy(TicketResult)`，让查单和结构化输出一步到位。",
                "result_summary": "Agent 先调用查单工具拿到 `A100` 状态，最终在 `structured_response` 里产出合法的 `TicketResult`（`order_id='A100'`、`status='shipped'`）。",
                "explain": [
                    {"target": "class TicketResult(BaseModel) 约定输出字段", "text": "用 Pydantic 明确规定工单必须包含 `order_id`、`status`（封闭枚举）和 `summary`，省去事后自己写正则从自然语言里抠字段的痛苦。"},
                    {"target": "response_format=ToolStrategy(TicketResult)", "text": "本地 Ollama 经 OpenAI 兼容层接入时，原生 JSON Schema 响应模式兼容性参差不齐；显式选用 `ToolStrategy` 会通过工具调用机制约束最终结构，在兼容端点上更稳。"},
                    {"target": "从 result['structured_response'] 直接拿对象", "text": "运行完成后直接读取 `structured_response`，拿到的就是校验通过的 `TicketResult` 实例，字段类型和枚举值全部有保障。"},
                ],
                "modify": [
                    {"change": "给工单增加“是否需要人工跟进”布尔字段", "how": "在 `TicketResult` 里加上 `needs_human: bool = Field(description='是否需要转人工')`。"},
                    {"change": "在原生支持 Structured Outputs 的云端模型上使用更简洁写法", "how": "对接 OpenAI / Gemini 官方接口时，可以直接传 `response_format=TicketResult` 让框架自动选最优策略。"},
                ],
                "limits": "需要底层模型支持稳定的 Tool Calling；如果运行后 `structured_response` 为空，通常说明小模型没有按要求触发结构化收尾工具，需调优提示词或换更强模型。",
            },
            "agentic-rag-retrieve-tool": {
                "title": "按需检索（Agentic RAG）：把知识库搜索做成工具，闲聊不查、问业务才查",
                "goal": "传统固定两步 RAG（不管用户问什么都先搜一遍知识库）有两个毛病：用户说句“你好”也白搜一遍浪费时间，而且搜一次没搜全也不会换词再搜。把 BM25 检索包装成 `@tool` 交给 `create_agent`，就能让模型自己判断什么时候该去查资料、什么时候直接聊天。",
                "result_summary": "面对知识库业务问题时 `retrieve_called=True` 并基于文档作答；面对纯闲聊时 `retrieve_called=False` 直接回复，不白跑检索。",
                "explain": [
                    {"target": "把检索函数包成 @tool 交给 Agent 自主调度", "text": "把“检索知识库”变成和查天气一样的普通工具，并在工具说明里写清“查售后/产品文档时调用，普通打招呼不要调”。"},
                    {"target": "对比固定 2-Step RAG vs Agentic RAG", "text": "固定两步每次必查、延迟稳定且省一次决策；Agentic RAG 更聪明（能跳过闲聊、甚至改写关键词多查几次），但多了一轮工具决策延迟。"},
                    {"target": "检查消息里的 ToolMessage 确认是否真的触发检索", "text": "通过检查返回消息列表中是否出现检索工具调用，可以客观验证“该查的查了、不该查的没查”。"},
                ],
                "modify": [
                    {"change": "把 BM25 关键词检索换成向量语义检索（支持中文提问）", "how": "在 `@tool` 内部把 `bm25_search(...)` 替换成 `vector_store.similarity_search(query, k=3)`。"},
                    {"change": "允许模型在第一次没搜到时换个关键词再搜一次", "how": "在 `system_prompt` 里补充“若首轮检索结果不含答案，可换同义词再调一次检索工具，最多两次”。"},
                ],
                "limits": "本例用的简易 BM25 默认按空格分词，适合英文和精确代码/编号，对连续中文长句召回较弱；另外 9B 级本地小模型偶尔会出现该查没查的情况，需收紧提示词约束。",
            },
            "basic-linear-workflow": {
                "title": "用 StateGraph 搭第一条 3 步顺序工作流（检验 → 补全 → 汇总）",
                "goal": "在 LangChain 1.x 生态里，遇到需要严格按步骤流转的业务编排，标准工具就是内置配合的 LangGraph `StateGraph`。本案例不调大模型，用最简 3 步订单流水线带你秒懂“共享状态字典 + 节点只返回增量字段 + 一次 invoke 跑通”。",
                "result_summary": "合法订单输出 `OK|#订单号|等级` 摘要，非法订单输出 `FAIL` 摘要。",
                "explain": [
                    {"target": "OrderState(TypedDict) 统一流转单", "text": "整条流水线共用一张结构清晰的状态表，每一步都可以读前面步骤写好的字段，不再需要把七八个临时变量一层层传来传去。"},
                    {"target": "节点函数只返回本步改动", "text": "比如校验节点只需 `return {'valid': True}`，框架会自动把增量合并进总状态，代码极度清爽。"},
                    {"target": "START → validate → enrich → summarize → END", "text": "用固定边串起执行顺序，编译后一次 `invoke` 就能拿到最终汇总结果，后续想加分支、重试或存档点都可以直接在这张图上生长。"},
                ],
                "modify": [
                    {"change": "在 `enrich` 之后增加一个大模型润色节点", "how": "新增 `polish(state)` 节点调用聊天模型把摘要改写成客服口吻，再用 `add_node` 串进 `summarize` 之后。"},
                    {"change": "查看每一步跑完时的中间状态", "how": "把 `app.invoke(...)` 换成 `for step in app.stream(..., stream_mode='updates'): print(step)`。"},
                ],
                "limits": "纯线性规则演示，不包含条件分支、异常重试或持久化记忆；更复杂的路由与并行模式可继续参考本组其他工作流案例。",
            },
            "basic-pydantic-extract": {
                "title": "从一段中文邮件里自动抽出姓名、邮箱、电话（Pydantic 结构化提取）",
                "goal": "每天要从几十封邮件、简历或聊天记录里手动抄联系人进表格？用 `model.with_structured_output(Contact)` 配合 Pydantic 模型定义字段，大模型就会把一段杂乱文字直接变成干净的 JSON 对象，原文没提到的字段乖乖填 `null` 而不瞎编。",
                "result_summary": "从中文邮件样例中精准抽出 `name`、`email`、`phone` 三个字段并打印经 Pydantic 校验的 JSON（原文缺失项为 `null`）。",
                "explain": [
                    {"target": "Contact(BaseModel) 全部设为 str | None", "text": "把每个字段都标注为可空并在 `Field(description=...)` 里写明“缺失则为 null”，这是防止大模型在找不到电话或邮箱时硬编假数据的关键技巧。"},
                    {"target": "llm.with_structured_output(Contact)", "text": "给聊天模型套上一层结构化输出约束，调用后拿到的直接就是已经通过类型校验的 `Contact` 对象，不用再自己手写 JSON 解析和报错处理。"},
                    {"target": "结构化提取的最小入口模式", "text": "掌握这 20 行代码后，发票金额抽取、合同条款抽取、简历解析全都是换一个 Pydantic 类定义而已。"},
                ],
                "modify": [
                    {"change": "一次从一篇文档里抽出多个联系人（列表）", "how": "外层再包一层模型：`class ContactList(BaseModel): contacts: list[Contact]`，把 `ContactList` 传给 `with_structured_output`。"},
                    {"change": "对邮箱字段做更严格的格式校验", "how": "把 `email: str | None` 配合 Pydantic 的 `@field_validator` 检查必须包含 `@` 符号。"},
                ],
                "limits": "结构化输出只保证“字段名和类型合法”，不能 100% 保证模型没抄错数字；关键业务入库前仍建议加正则或人工抽检。另外带思考过程的本地模型需要留足 `max_tokens`，否则思考还没结束就截断会导致空输出。",
            },
            "basic-vector-rag": {
                "title": "从零跑通本地知识库问答（向量 RAG）：读文档 → 切块 → 建索引 → 检索作答",
                "goal": "大模型并不知道你公司内部的售后政策或私人笔记。**RAG（检索增强生成）** 的思路很朴素：先把本地 Markdown 文档切成小段、转成语义向量存进内存库；用户提问时先搜出最相关的几段原文，连同问题一起交给模型照着回答。",
                "result_summary": "打印检索命中的文档块编号与来源文件，并基于售后政策原文准确回答退货天数窗口。",
                "explain": [
                    {"target": "RecursiveCharacterTextSplitter（先把长文切小块）", "text": "整篇文档太长既塞不进上下文又容易稀释重点；按字数并留一点首尾重叠（`chunk_overlap`）切分成小段落，保证重要句子不会被生硬拦腰斩断。"},
                    {"target": "OpenAIEmbeddings + InMemoryVectorStore（语义索引）", "text": "用嵌入模型把每段文字变成一串代表语义的数字向量存进内存向量库；检索时哪怕用户换了同义词提问，也能按意思相近搜出来。"},
                    {"target": "把搜出来的原文拼进 Prompt 让模型据实作答", "text": "把 Top-K 相关片段放进上下文，并明确指示模型“只根据提供的资料回答”，大幅减少胡说八道。"},
                ],
                "modify": [
                    {"change": "一次多召回几段原文提高覆盖率", "how": "把检索参数 `k=2` 调大到 `k=4` 或 `k=5`。"},
                    {"change": "文档很多时把向量索引持久化存到硬盘（不用每次重启重新嵌入）", "how": "把 `InMemoryVectorStore` 换成 `Chroma`、`Qdrant` 或 `FAISS` 本地持久化向量库。"},
                ],
                "limits": "`InMemoryVectorStore` 进程退出就会清空；一旦更换了 Embedding 嵌入模型，之前建的向量索引必须全部重建；中文文档的切分效果还高度依赖 `chunk_size` 和分隔符设置。",
            },
            "bm25-keyword-hit": {
                "title": "用 BM25 关键词检索精准命中错误码文档（无需任何大模型，纯离线秒查）",
                "goal": "向量语义检索很擅长理解意思，但遇到 `ERR-4021`、产品型号 `SKU-9981` 这种精确代码时，向量往往会“大概差不多”把 `ERR-4022` 排到前面。此时传统经典的 **BM25 关键词检索** 反而一击即中，而且完全离线、零模型开销、毫秒级返回。",
                "result_summary": "从本地 `error_codes.md` 中精准命中 `id=ERR-4021` 对应的支付拒付说明行。",
                "explain": [
                    {"target": "BM25 为什么特别适合查错误码、专有名词和单号", "text": "BM25 基于精确词频和逆文档频率打分（词越稀有权重越高），像 `ERR-4021` 这种只在某一行出现过的精确编码，得分会断层式排第一。"},
                    {"target": "零 LLM、零 Embedding，纯本地毫秒级离线跑通", "text": "不需要启动 Ollama 也不需要联网调任何 API，只要本地有文本就能跑，非常适合先做初筛或和向量检索组合成混合检索。"},
                    {"target": "把每行解析成带 metadata 的 Document", "text": "保持统一的 LangChain `Document(page_content=..., metadata={'id': ...})` 结构，方便后续无缝接入任何 RAG 或混合检索链路。"},
                ],
                "modify": [
                    {"change": "让 BM25 支持中文长句分词检索", "how": "接入 `jieba.lcut` 替换默认的按空格分词，中文关键词召回率会立刻大幅提升。"},
                    {"change": "返回前 3 条候选结果做模糊排查", "how": "把 `bm25_search(..., k=1)` 里的 `k` 改成 `3`。"},
                ],
                "limits": "默认空白分词对没有空格的中文句子效果较弱，且无法理解同义词（比如文档写“退货”而用户搜“退款”就搜不到），遇到语义问法需要结合向量检索。",
            },
            "classify-ticket-literal": {
                "title": "用 Literal 封闭标签给客服工单自动分类，杜绝模型自创奇怪分类名",
                "goal": "让大模型做工单分类时，如果不加约束，它今天返回“物流问题”、明天返回“快递丢件”、后天返回“Shipping”，下游统计表根本没法汇总。用 Python 的 `Literal['billing', 'shipping', 'product', 'other']` 把标签死死锁进 4 个固定值里，再附一句分类理由，直接对接生产系统。",
                "result_summary": "对丢件投诉输出封闭集合内的合法 `label`（如 `shipping`）以及一句简短中文 `reason`。",
                "explain": [
                    {"target": "Literal['billing', 'shipping', 'product', 'other'] 封闭枚举", "text": "在 Pydantic 模型里用 `Literal` 锁死可选值范围，模型只能四选一，绝不会自由发挥造出第 5 个标签名。"},
                    {"target": "要求同时输出简短 reason（理由字段）", "text": "让模型先给一句理由再定分类（或同步输出理由），既方便人工抽检定位误判原因，也往往能顺带提升分类准确率。"},
                    {"target": "始终保留 'other' 兜底分类", "text": "遇到确实不属于账单、物流、产品的杂项留言时给模型一个合法出口，避免它被逼着硬塞进错误类别。"},
                ],
                "modify": [
                    {"change": "允许一条复合工单同时打多个标签（如既要退款又投诉物流）", "how": "把 `label` 改成 `labels: list[Literal['billing', 'shipping', 'product', 'other']]`。"},
                    {"change": "增加一个分类置信度字段方便低置信度转人工", "how": "加上 `confidence: Literal['high', 'medium', 'low']`，遇到 `low` 自动路由给人工复核。"},
                ],
                "limits": "以后业务增加或修改分类标签时，必须同步更新 Pydantic Schema、提示词说明和离线评测集；本案例只取单一主标签，无法直接表达多意图工单。",
            },
            "command-route-update": {
                "title": "在分类节点里用 Command 一步完成“打标签 + 跳转到紧急/普通分支”",
                "goal": "写工单分流工作流时，往往在“分类”这一步既要把分类标签写进状态表，又要立刻决定下一步跳去“紧急处理”还是“普通处理”。用 `Command(update={'label': ...}, goto=...)` 一次返回搞定两件事，不用在节点外再另写条件边函数。",
                "result_summary": "两路测试工单分别被打上 `urgent` 或 `normal` 标签，并自动跳入对应节点输出带标签前缀的处理结果。",
                "explain": [
                    {"target": "Command(update={'label': ...}, goto='urgent_node')", "text": "把“修改状态”和“指明下一站去哪”合二为一，代码逻辑全收拢在 `classify` 节点内部，省去拆成节点 + 路由函数两处维护。"},
                    {"target": "返回注解 Command[Literal['urgent_node', 'normal_node']]", "text": "明确告诉 LangGraph 编译器这个节点所有可能的跳转去向，既能自动画出完整的流程图，也能提前发现拼错节点名的问题。"},
                    {"target": "同一节点不要混用 Command 和 add_conditional_edges", "text": "选一种路由风格保持一致：这里全程用 `Command` 控制分流，清晰不易冲突。"},
                ],
                "modify": [
                    {"change": "把关键词分类升级为大模型分类器", "how": "在 `classify` 节点内调用结构化分类模型拿到紧急程度，再根据结果返回对应的 `Command(goto=..., update=...)`。"},
                    {"change": "新增一条“垃圾广告直接丢弃结束”的快捷路径", "how": "在判断命中广告时直接返回 `Command(goto=END, update={'label': 'spam', 'result': '已拦截'})`。"},
                ],
                "limits": "本例采用关键字判断演示 `Command` 的 `update + goto` 用法；`Command(resume=...)` 用于人工审批恢复的用法见 `human-approve-action`。",
            },
            "describe-image-standard": {
                "title": "用标准 image content block 把本地图片发给视觉大模型并生成中文描述",
                "goal": "以前给不同大模型传图片，OpenAI 写 `image_url`、Anthropic 写 `source.base64`，换个模型就得重写消息格式。LangChain v1 推出了跨厂商通用的标准图片内容块（`create_image_block`），把本地图片转成标准块送给本机视觉模型，一套写法通吃各家。",
                "result_summary": "打印实际调用的视觉模型名，以及模型针对本地样例图生成的一句中文描述。",
                "explain": [
                    {"target": "create_image_block(base64=..., mime_type=...)", "text": "把本地图片读成字节并做 Base64 编码后，用官方辅助函数包成标准 `{type: 'image', base64: ..., mime_type: ...}` 块，底层适配器会自动翻译成目标厂商要求的格式。"},
                    {"target": "HumanMessage(content=[文字指令块, 图片块])", "text": "多模态消息的 `content` 不再是纯字符串，而是一个内容块列表——把“用一句中文描述这张图”和图片块拼在一起发出去。"},
                    {"target": "本地隐私图片不出内网", "text": "搭配本机 Ollama 视觉模型，本地截图、发票或合同照片无需上传公网即可完成看图理解。"},
                ],
                "modify": [
                    {"change": "一次同时传两张图让模型找不同", "how": "在 `HumanMessage(content=[...])` 的列表里连续放入两个 `create_image_block(...)` 即可。"},
                    {"change": "改成看图提取结构化 JSON（如发票金额与日期）", "how": "把图片消息喂给 `vision_model.with_structured_output(InvoiceSchema)`。"},
                ],
                "limits": "需要本机 Ollama 已拉取支持视觉输入的多模态模型（普通纯文本模型无法看图）；尺寸极小或纯色测试图的视觉描述可能比较简略。",
            },
            "first-create-agent": {
                "title": "用 LangChain 1.x 新入口 create_agent 从零创建第一个中文问答助手",
                "goal": "如果你在网上看过各种老版本 `AgentExecutor` 或 `initialize_agent` 教程，先忘掉它们——LangChain 1.x 已经把创建助手统一成了极其简洁的 `create_agent(model=..., tools=..., system_prompt=...)`。本案例先不挂任何工具，带你跑通最干净的最小助手。",
                "result_summary": "调用 `agent.invoke(...)` 后，终端打印出助手返回的完整中文问候语。",
                "explain": [
                    {"target": "create_agent(model, tools=[], system_prompt=...)", "text": "一行组装出完整的 Agent 应用（底层自动基于 LangGraph 编译）；先传空工具列表 `tools=[]` 把环境连通性和提示词语气验证顺畅，再逐步往上挂工具。"},
                    {"target": "入参固定为 {'messages': [{'role': 'user', 'content': '...'}]}", "text": "LangChain 1.x 的 Agent 统一接收标准对话消息列表，返回值里的 `result['messages'][-1].content` 就是助手最新的回复文本。"},
                    {"target": "平滑升级路线", "text": "用 `create_agent` 搭出来的骨架，后面想加工具、加 `checkpointer` 记忆、加 `middleware` 审批、加 `response_format` 结构化输出，全都是直接传参数扩展，不用推倒重写。"},
                ],
                "modify": [
                    {"change": "修改助手性格为“严谨的财务助理”", "how": "直接改写 `system_prompt` 里的角色设定文本。"},
                    {"change": "给这个最小助手加上第一个查天气工具", "how": "把一个带类型注解和 docstring 的函数放进 `tools=[get_weather]`（详见 `weather-tool-agent` 案例）。"},
                ],
                "limits": "没挂任何工具时，助手无法联网或读取本地文件，只能依赖底座模型自带的知识作答；本地运行需提前启动 Ollama 并拉好对应聊天模型。",
            },
            "graph-parallel-join": {
                "title": "同时并行检查库存与物流，两路都查完后自动汇总成一句中文结论",
                "goal": "当两条检查逻辑互不依赖（一边查仓库库存、一边算快递时效），让它们在工作流里同时并行跑，再等两路都交卷后汇总成一句话，比串行省一半时间。本案例演示 LangGraph 原生的图级多边并行与汇合（区别于老式链式写法 `RunnableParallel`）。",
                "result_summary": "库存与配送两路并行检查完成后，汇合节点输出同时包含缺货和慢配送信息的中文结论。",
                "explain": [
                    {"target": "从 START 拉出两条并行边（fan-out）", "text": "`START → check_stock` 和 `START → check_delivery` 会在同一个执行步骤里并发触发，各自独立计算自己的字段。"},
                    {"target": "并行分支各写不同字段，避免写冲突", "text": "库存节点只写 `stock_note`，物流节点只写 `shipping_note`，互不覆盖；如果两个并行节点需要往同一个列表里追加元素，则必须配 `Annotated[list, operator.add]` 合并器。"},
                    {"target": "两条边共同连进 join 节点自动同步（fan-in）", "text": "`join` 节点会自动等待上游两条并行路径全部完成才开始执行，保证汇总时两项信息都已就绪。"},
                ],
                "modify": [
                    {"change": "再并行加第三路“用户会员等级检查”", "how": "在 `CheckState` 中加 `vip_note: str`，注册 `check_vip` 节点并从 `START` 连过去、再连到 `join`。"},
                    {"change": "在真实项目中把两个节点改成并发查不同微服务接口", "how": "把节点改成 `async def` 并用 `httpx.AsyncClient` 发请求，调用图时改用 `await app.ainvoke(...)` 实现真正异步并发。"},
                ],
                "limits": "固定并行边适合提前知道有哪几个分支的场景；如果分支数量要根据运行时列表动态决定（比如列表有 5 个商品就并行跑 5 路），请改用 `send-map-reduce` 案例里的 `Send` 模式。",
            },
            "human-approve-action": {
                "title": "在自定义工作流里用 interrupt() 暂停退款审批，人工批准后再落库",
                "goal": "如果业务是用 LangGraph 自己编排的自定义流程图（而不是 `create_agent`），遇到发钱、删数据这种关键节点时，只需在审批节点里写一行 `interrupt({...})` 就能把整个图稳稳暂停下来，等人工审核通过后再用 `Command(resume='approve')` 从断点继续。",
                "result_summary": "第一次调用在审批节点暂停并打印待审金额 payload；传入 `Command(resume='approve')` 恢复后，最终状态变为 `refunded:500`。",
                "explain": [
                    {"target": "decision = interrupt({'action': 'refund', 'amount': ...})", "text": "运行到这行时图会立刻停住并保存快照，把待审信息通过返回值的 `__interrupt__` 抛给调用方展示给人工。"},
                    {"target": "Command(resume='approve') 注入人工决定并续跑", "text": "人工审批后，用同一个 `thread_id` 把结果塞进 `Command(resume=...)` 再次 `invoke`，`interrupt()` 就会把 `'approve'` 作为返回值交给 `decision`，流程继续前进。"},
                    {"target": "关键安全铁律：把真正扣款放到审批节点的下一跳", "text": "恢复执行时会从被中断节点（`ask_approval`）的开头重跑一遍；把真正产生退款副作用的逻辑放在后面的独立节点里，才能确保绝不会重复扣款。"},
                ],
                "modify": [
                    {"change": "演示人工点击“拒绝”时的处理逻辑", "how": "恢复时传 `Command(resume='reject')`，后续节点检测到非 `'approve'` 即跳过退款并写入拒绝状态。"},
                    {"change": "跨天等待审批不丢状态", "how": "把演示用的 `InMemorySaver()` 换成持久化数据库存档器（如 `SqliteSaver` / `PostgresSaver`）。"},
                ],
                "limits": "本例用 `InMemorySaver` 仅在当前进程存活期间有效；生产审批系统还必须做好审批接口权限校验（确认是财务本人点批准）以及退款下游的幂等防重。",
            },
            "hybrid-bm25-vector-rrf": {
                "title": "混合检索（BM25 + 向量）并用 RRF 倒数排名融合，兼顾精准词与语义理解",
                "goal": "纯向量检索容易漏掉精确型号/术语，纯 BM25 又听不懂同义词改写——生产级知识库最常用的解法是**两条腿走路（混合检索）**：同一批文档块同时跑 BM25 和向量检索，再用 **RRF（倒数排名融合）** 算法把两份榜单合并成一份更准的最终排名。",
                "result_summary": "分别打印 BM25 和向量检索各自召回的文档 ID 榜单，以及经 RRF 算法融合后的最终 Top-K 排序。",
                "explain": [
                    {"target": "为什么需要两路检索互补", "text": "BM25 抓字面精确匹配（错误码、专名、缩写），向量检索抓意思相近（换种问法也能搜到），两路各自返回一份候选列表。"},
                    {"target": "RRF（Reciprocal Rank Fusion）怎么算融合分", "text": "不需要去对齐两套完全不同量纲的相似度分数——只看每篇文档在两份榜单里的“名次”，按 `1 / (k + 名次)` 累加（通常 `k=60`）；两路都排靠前的文档综合分最高，单路拔尖的也能留下来。"},
                    {"target": "不依赖已淘汰的 langchain-community 旧包", "text": "直接用轻量本地 BM25 实现加上 `InMemoryVectorStore` 与纯 Python RRF 公式，零弃用警告、逻辑完全透明可调。"},
                ],
                "modify": [
                    {"change": "给向量检索和 BM25 分配不同权重（比如更偏重语义 0.7 : 0.3）", "how": "在累加 RRF 分数时给向量路乘 `0.7`、BM25 路乘 `0.3` 即可实现加权 RRF。"},
                    {"change": "在融合后的 Top-K 基础上直接接大模型生成回答", "how": "把融合后排前 3 的 `Document.page_content` 拼成上下文喂给 `ChatOpenAI`，就升级成完整混合 RAG。"},
                ],
                "limits": "本案例专注演示检索与融合排序，不包含最终生成环节；向量路依赖本地 Embedding 模型，BM25 路在中文场景下建议换用 `jieba` 分词以提升效果。",
            },
            "init-chat-model-timeout": {
                "title": "用统一入口 init_chat_model 初始化聊天模型，并配好超时与重试防卡死",
                "goal": "以前换一家大模型就要换一个类名（`ChatOpenAI`、`ChatAnthropic`、`ChatGoogleGenerativeAI`）。LangChain 1.x 推荐用统一工厂函数 `init_chat_model(...)` 一站式初始化，并在第一天就顺手把 `timeout`（超时秒数）和 `max_retries`（失败重试次数）配好，防止线上请求无限挂起。",
                "result_summary": "打印生效模型名与超时秒数，成功连上本机 Ollama 兼容接口并拿回一句中文回复。",
                "explain": [
                    {"target": "init_chat_model(model_name, ...)", "text": "统一的模型创建入口，传入厂商标识或 OpenAI 兼容端点参数即可拿到标准聊天模型对象，后续切换云端或本地模型只需改配置。"},
                    {"target": "显式设置 timeout 与 max_retries", "text": "不设超时的网络请求一旦遇到服务端假死会永远卡住整个线程；配好合理超时和重试次数是工程化调用的底线。"},
                    {"target": "本地思考模型关闭冗长思考（extra_body.think=False）", "text": "针对带深度思考链的本地模型，简单问答或冒烟测试时显式关掉思考过程，可以大幅缩短首字响应时间。"},
                ],
                "modify": [
                    {"change": "用环境变量调大或调小等待超时秒数", "how": "运行前设置 `export CHAT_TIMEOUT=60` 即可动态覆盖默认超时配置。"},
                    {"change": "开启确定性较低温度输出", "how": "在 `init_chat_model(...)` 里追加 `temperature=0.0`。"},
                ],
                "limits": "本地 Ollama 首次把大模型从硬盘加载进显存（冷启动）时耗时较长，如果把 `timeout` 设得太小（如 5 秒），冷启动第一次请求很容易超时失败。",
            },
            "intent-conditional-router": {
                "title": "用条件边（add_conditional_edges）按工单意图分流到 FAQ 或人工客服",
                "goal": "当用户问题分为“看规则就能自助解决”和“必须转人工处理”两类时，可以用 `add_conditional_edges` 在流程图里架一个岔路口：路由函数扫一眼输入，含“政策”就拐进 FAQ 节点，否则拐进人工工单节点。",
                "result_summary": "两条测试输入分别命中 FAQ 节点和人工工单节点，各自打印带 `FAQ:` / `TICKET:` 前缀的结果。",
                "explain": [
                    {"target": "route_intent(state) 纯路由判断函数", "text": "只读状态、不改状态，返回 `'faq'` 或 `'ticket'` 两个分支名之一，职责非常纯粹。"},
                    {"target": "add_conditional_edges(START, route_intent, ...)", "text": "在图构建阶段集中声明“出口名 → 目标节点”的映射表，整张图的流向在 `build_graph()` 一处就能一览无余。"},
                    {"target": "不和同一节点的 Command 路由混用", "text": "如果分支逻辑只需要读状态做选择、不需要同时改状态，用条件边最清晰；需要同时改状态并跳转则看 `command-route-update`。"},
                ],
                "modify": [
                    {"change": "把关键字判断换成多关键词集合或正则匹配", "how": "把 `'政策' in state['text']` 改成 `any(k in state['text'] for k in ('政策', '退货', '质保'))`。"},
                    {"change": "在分流前加一个大模型意图分类节点", "how": "先走 `classify_llm` 节点把分类结果写入 `state['intent']`，再让条件边按 `state['intent']` 分流。"},
                ],
                "limits": "关键字规则只适合演示确定性分支，真实用户口语千变万化（如“能退钱吗”不含“政策”），生产场景应升级为小模型或分类器。",
            },
            "load-csv-rows": {
                "title": "把本地 CSV 表格按行加载成 LangChain Document，并把关键列放进 metadata",
                "goal": "想让知识库能搜商品表或工单 CSV 时，不能直接把整张表当一整块乱糟糟的纯文本塞进去。本案例用 Python 标准库 `csv` 写一个十几行的轻量 `BaseLoader`，把每一行转成一条独立的 `Document`，并把 `sku` 和 `category` 存进 `metadata` 方便后续精确过滤。",
                "result_summary": "成功读取 `products.csv` 的全部行并打印总行数以及第一条 `Document` 的 `metadata` 与文本内容预览。",
                "explain": [
                    {"target": "继承 BaseLoader 并实现 lazy_load() 生成器", "text": "实现 `lazy_load()`（用 `yield` 逐行吐出 `Document`）后，自动同时获得流式省内存的 `lazy_load()` 和一次性全加载的 `load()` 两个标准方法，且无需依赖已日落的 `langchain_community` 旧包。"},
                    {"target": "把 sku / category 拆进 metadata，其余列拼进 page_content", "text": "正文放给大模型和向量检索看的描述信息，结构化编号和分类放进 `metadata`，以后检索时就能做“只搜数码类商品”这样的元数据过滤。"},
                    {"target": "每行格式化成“列名: 值”键值对文本", "text": "相比裸逗号分隔值，带上列名后大模型一眼就能看懂每个数字代表价格还是库存。"},
                ],
                "modify": [
                    {"change": "把更多列（如 `brand`）也放进 `metadata` 供过滤", "how": "把顶部常量改成 `METADATA_COLUMNS = ('sku', 'category', 'brand')`。"},
                    {"change": "读取 Windows Excel 导出带 BOM 头的中文 CSV", "how": "打开文件时把 `encoding='utf-8'` 改成 `encoding='utf-8-sig'`，自动去掉首行乱码字符。"},
                ],
                "limits": "假定 CSV 第一行为标准表头、UTF-8 编码且每行不太长；如果某个单元格本身是几千字长文，加载后仍需再过一遍文本切分器（TextSplitter）。",
            },
            "load-pdf-pages-local": {
                "title": "按页读取本地 PDF 文本，并自动保留每页页码（metadata.page）方便引用溯源",
                "goal": "把 PDF 手册或合同喂给知识库之前，第一步是把文字一页页抽出来，同时记住“这段话来自第几页”，否则后面回答问题时没法告诉用户出处。本案例直接用 `pypdf` 封装一个极简 `BaseLoader`，按页生成带 `page` 页码的 `Document`，干净利落且零弃用警告。",
                "result_summary": "读取本地样例 PDF，打印总页数以及每一页的 0 基页码索引与文本预览。",
                "explain": [
                    {"target": "用 pypdf + 轻量 BaseLoader 替代旧版 community PyPDFLoader", "text": "核心代码不到 15 行，完全掌控提取逻辑和异常处理，不再受旧版 `langchain_community` 弃用警告和多余重依赖拖累。"},
                    {"target": "每页生成一个 Document 并写入 metadata={'source': ..., 'page': idx}", "text": "保留文件名和页码（从 0 开始计数，展示给人类时加 1 即可），后续无论切块还是建向量库，每块都会继承这份出处信息。"},
                    {"target": "lazy_load() 逐页产出节省内存", "text": "面对几百页的大型技术手册也能一页一页流式读取，不会瞬间把内存占满。"},
                ],
                "modify": [
                    {"change": "跳过空白页或纯图片无文字页", "how": "在 `yield` 前加一句 `if not text.strip(): continue`，避免把空文档塞进向量库。"},
                    {"change": "把页码改成人类习惯的从 1 开始编号", "how": "在写入 metadata 时存 `'page': idx + 1`（注意团队内部统一约定即可）。"},
                ],
                "limits": "`pypdf` 只能提取 PDF 里自带的“可选中文字层”；如果是扫描件或纯图片拼成的 PDF，提取出来会是空字符串，必须先走 OCR（如 `pytesseract` 或视觉大模型）识别文字。",
            },
            "loop-until-pass": {
                "title": "搭一条“生成 → 评审 → 不合格打回重写”的质量把关循环（带上限防死循环）",
                "goal": "AI 写初稿常有疏漏，想让它自动按标准反复打磨直到达标，就需要一个“生成 → 检查 → 没过就回炉重写”的循环（Evaluator-Optimizer 模式）。本案例用条件边搭出这条闭环，并配好 `MAX_ATTEMPTS = 4` 强行兜底，绝不让程序陷入死循环。",
                "result_summary": "草稿在前两轮未达标被自动打回改进，第 3 轮满足要求（含“完成”且长度 ≥ 8）顺利通过，打印最终草稿、尝试次数与评审意见。",
                "explain": [
                    {"target": "generate → evaluate → 条件边判断是否回跳", "text": "每次生成新草稿后交给评审节点打分；条件边看到 `passed=False` 且 `attempts < MAX_ATTEMPTS` 就指回 `generate` 继续改，达标或超次就走 `END`。"},
                    {"target": "硬计数器 MAX_ATTEMPTS 兜底防无限烧钱", "text": "只要图里有环，就必须有明确的次数上限，防止评审标准过严时模型反复重写几百次拖垮预算。"},
                    {"target": "把 critique 意见喂回下一轮生成", "text": "评审节点指出具体哪里不达标（例如“长度不足”），下一轮生成才能有的放矢地补齐。"},
                ],
                "modify": [
                    {"change": "把规则检查换成真实代码单测或大模型打分", "how": "在 `evaluate` 里运行校验函数或让另一个评审 LLM 返回 `{passed: bool, critique: str}`。"},
                    {"change": "区分“质量没达标重改”与“接口网络报错重试”", "how": "质量打回靠这里的图循环；单次节点抛网络异常的自动重试则用 LangGraph 的 `RetryPolicy`。"},
                ],
                "limits": "本例用确定性规则模拟质量门，不依赖外部模型；真实大模型自评有时会“自己给自己打高分”，建议尽可能用客观代码/规则检查或换更强的独立评审模型。",
            },
            "model-fallback-on-timeout": {
                "title": "主模型超时或故障时，用 with_fallbacks 自动切到备用模型不中断业务",
                "goal": "线上调用云端主力模型时，偶尔会遇上接口超时或限流；如果不做兜底，用户页面直接弹出 500 报错。LangChain 的 `Runnable.with_fallbacks([backup])` 让你用一行代码给主链挂上备胎：主链一抛超时异常，立刻无缝切换备用本地模型继续吐出可用回答。",
                "result_summary": "主链故意抛出 `TimeoutError` 模拟超时，触发 `with_fallbacks` 自动回退到本机模型，成功打印带 `[fallback]` 标记的回复。",
                "explain": [
                    {"target": "primary.with_fallbacks([backup], exceptions_to_handle=(TimeoutError,))", "text": "把主链和备用链打包成一个新的统一对象；外部调用方照常调 `.invoke(...)`，根本不用关心背后有没有发生切换。"},
                    {"target": "精准限定 exceptions_to_handle", "text": "只对超时、限流、连接断开等可恢复故障切备胎，而不要把代码写错的 `TypeError` 也默默吞掉切走，避免掩盖真实 Bug。"},
                    {"target": "串联多级备胎（云端主力 → 云端轻量 → 本机保底）", "text": "`with_fallbacks` 接收一个列表，可以按优先级排好多个备用模型，依次尝试直到成功。"},
                ],
                "modify": [
                    {"change": "把常见网络异常一并纳入自动回退范围", "how": "把 `exceptions_to_handle` 扩成 `(TimeoutError, ConnectionError, httpx.TimeoutException)`。"},
                    {"change": "在备用模型回复前加上日志告警通知运维", "how": "在备用链前面拼一个 `RunnableLambda` 打一条 `logging.warning('主模型超时，已切备用')`。"},
                ],
                "limits": "不同 SDK 抛出的超时异常类名各不相同（如 `httpx.ReadTimeout`、`openai.APITimeoutError`），生产接入时务必核对真实异常类并放进 `exceptions_to_handle`。",
            },
            "multi-tool-agent": {
                "title": "同一 Agent 挂上“查天气”和“查订单”两个工具，按用户提问自动挑对的工具",
                "goal": "当助手身兼数职（既能查天气又能查订单），不需要你手写一堆 `if '天气' in question:` 来分派——把两个工具函数一起放进 `create_agent(..., tools=[get_weather, find_order])`，大模型会自己读懂用户意图，精准挑选对应的那个工具去执行。",
                "result_summary": "分别提出查订单和查天气两个问题，Agent 准确为第一个问题调 `find_order`、为第二个问题调 `get_weather` 并各自给出最终答复。",
                "explain": [
                    {"target": "工具的 docstring 就是模型的“选人说明书”", "text": "大模型看不到函数内部代码，它完全靠函数名、参数名和第一行中文说明（docstring）来决定“该叫谁干活”，所以不同工具的描述一定要边界清晰、互不重叠。"},
                    {"target": "一次注册、按需路由", "text": "把所有工具放进同一个 `tools=[...]` 列表，用户问订单它只调订单工具，问天气只调天气工具，甚至一句话同时问两件事时还能连调两个。"},
                    {"target": "纯函数无需额外装饰器也能传进 create_agent", "text": "在 LangChain 1.x 里，只要普通 Python 函数写清楚类型注解和文档字符串，直接放进 `tools` 列表就会自动被转换成标准工具。"},
                ],
                "modify": [
                    {"change": "给工具加上更细的参数说明防止模型传错格式（比如订单号格式）", "how": "在 docstring 或 Pydantic `args_schema` 里写明 `order_id: 形如 A100 的订单编号`。"},
                    {"change": "打印本次对话到底调用了哪个工具方便调试", "how": "遍历返回结果 `res['messages']`，打印类型为 `ToolMessage` 的 `msg.name` 和 `msg.content`。"},
                ],
                "limits": "如果挂载了太多功能描述很相似的工具（例如同时挂 3 个都叫“搜索”的工具），模型很容易选错；建议保持工具职责互斥，单 Agent 工具数尽量控制在 10 个以内。",
            },
            "nl-filter-sql": {
                "title": "自然语言安全查库（进阶版）：先把人话转成封闭筛选条件，再跑参数化 SQL",
                "goal": "很多团队想做“用人话查数据库”，又怕直接让大模型写 SQL 会写错语法或注入漏洞。最稳妥的折中架构就是**两段式受控查询**：让大模型只负责把“哪些订单已经发货”翻译成封闭 Pydantic 枚举（`status='sent'`），真正的 SQL 仍然由你写死参数化模板执行！",
                "result_summary": "模型把自然语言准确解析为 `OrderFilter(status='sent')`，随后参数化 SQL 精准返回所有已发货订单 ID。",
                "explain": [
                    {"target": "OrderFilter(status: Literal['pending', 'sent', 'unsupported'])", "text": "把模型的输出自由度死死锁在 3 个枚举值里：问待发货出 `'pending'`，问已发货出 `'sent'`，问不相关的问题或试图搞破坏直接出 `'unsupported'`。"},
                    {"target": "绝对不让模型拼接 SQL 字符串", "text": "拿到校验通过的 `OrderFilter` 后，业务代码走参数化 `SELECT ... WHERE status = ?`，既享受了自然语言交互的便捷，又拥有传统后端 100% 的安全性。"},
                    {"target": "对 'unsupported' 给出礼貌拒答", "text": "当用户问了超出支持范围的问题（如“删掉所有订单”或“今天天气如何”），直接安全拦截而不碰数据库。"},
                ],
                "modify": [
                    {"change": "增加按时间范围或最低金额组合筛选", "how": "在 `OrderFilter` 里追加 `min_amount: float | None = None`，后端代码按非空字段动态拼装安全的参数化 `WHERE` 子句。"},
                    {"change": "把查出来的订单列表再喂回模型整理成一句汇报", "how": "拿到 `rows` 后拼成简短文本交给聊天模型润色成自然语言摘要。"},
                ],
                "limits": "这种受控模式只能支持你预先在 `OrderFilter` 里设计好的筛选维度，不能回答任意临时想出来的多表复杂统计（后者见 `sql-agent-chinook`）。",
            },
            "rag-answer-citations": {
                "title": "带“防瞎编引用校验”的向量 RAG：核对答案里的每个出处编号都真实来自本轮检索",
                "goal": "普通知识库问答就算让模型标出参考编号 `[doc-1]`，大模型有时还是会“张冠李戴”甚至凭空编造一个根本没检索到的编号。本案例在向量检索后要求模型输出结构化 `{answer, sources}`，并在代码里用集合子集断言 `set(sources) <= retrieved_ids` 做硬核接地校验。",
                "result_summary": "打印本轮检索命中的 `retrieved_ids`、合法 JSON 答案，以及通过校验的 `citation_check=ok`（若模型瞎编出处会直接抛 `ValueError` 拦截）。",
                "explain": [
                    {"target": "硬校验：sources 必须是 retrieved_ids 的子集", "text": "绝不只靠提示词口头嘱咐“请不要编造出处”——在代码层直接检查模型声明的每一个引用 ID 是否真的在本轮检索结果里出现过，出现幻觉编号立刻拦截。"},
                    {"target": "针对本地思考模型采用纯 JSON + Pydantic 校验", "text": "部分本地思考模型走 tool-calling 版 `with_structured_output` 容易卡住，本案例巧妙地让模型直接输出 JSON 文本再用 Pydantic 解析校验，既兼容又稳健。"},
                    {"target": "给前端展示“可点击核对的出处角标”打基础", "text": "有了校验过的 `sources` ID 列表，前端页面就能放心把每个编号渲染成可点击跳转到原文档段落的引用卡片。"},
                ],
                "modify": [
                    {"change": "遇到非法引用时自动让模型重写一次而不是直接报错退出", "how": "捕获 `ValueError` 后把“你引用了不存在的编号，请只从以下编号中选择”拼进提示词再重试一次。"},
                    {"change": "要求回答里不仅给文档 ID，还摘录一句原文佐证", "how": "在输出模型里增加 `quotes: list[str]` 字段，并在代码里检查摘录片段是否是检索原文的子串。"},
                ],
                "limits": "集合子集校验能确保“引用的文档 ID 真实存在”，但无法自动判断模型是不是曲解了那段原文的意思（深度事实忠实度评测需配合 Ragas / DeepEval 等评估工具）。",
            },
            "send-map-reduce": {
                "title": "用 Send 按列表动态派发并行任务，汇合后自动挑出最佳结果（Map-Reduce）",
                "goal": "当你要同时处理一批数量不固定的条目（比如输入 3 个主题就开 3 路、输入 8 个主题就开 8 路），最后再把所有产出合并并挑出最好的一条，固定画死的图边就不够用了。本案例演示 LangGraph 的 `Send` 动态扇出 + `operator.add` 自动汇总。",
                "result_summary": "按输入主题列表动态并行生成对应数量的笑话并汇总进 `jokes`，最终汇聚节点选出并打印一条 `best_joke`。",
                "explain": [
                    {"target": "Send('worker', {'topic': t}) 按需派生并行工人", "text": "路由函数根据 `state['topics']` 长度动态返回一组 `Send` 指令，每个工人只处理自己领到的那一个主题，彼此并行互不等待。"},
                    {"target": "Annotated[list[str], operator.add] 自动汇流结果", "text": "多个并行工人同时返回 `{'jokes': [...]}` 时，如果没有 `operator.add` 合并器就会报并发冲突；加上它后所有产出自动拼成一个完整列表。"},
                    {"target": "全部工人完工自动触发最终评优", "text": "汇聚节点会自动等所有动态派发的工人全部交卷，再统一从 `jokes` 里选出最佳一条写入 `best_joke`。"},
                ],
                "modify": [
                    {"change": "改成并行总结一份长报告的 10 个章节再合并全文摘要", "how": "把 `topics` 换成章节文本列表，工人节点调模型总结单章，汇聚节点把 10 份章摘要合成总摘要。"},
                    {"change": "往输入列表里增减主题数量体验自适应并行", "how": "修改传入的 `topics` 列表元素个数，图结构和节点代码完全无需改动。"},
                ],
                "limits": "本例用确定性查表模拟生成，不消耗大模型费用；真实接云端 LLM 时如果一次 `Send` 上百条，容易瞬间触发并发限流，建议配合批处理或限流控制。",
            },
            "sql-agent-chinook": {
                "title": "完整自然语言查库 Agent：自己先看有哪些表、查表结构，再写只读 SQL 回答统计问题",
                "goal": "面对一个不熟悉的多表数据库，怎么让 AI 回答“AC/DC 一共有多少张专辑”这种开放式聚合问题？本案例给 `create_agent` 配齐三把只读工具（列所有表名 → 看表字段结构 → 执行只读 SELECT），让它像真实数据分析师一样先摸清库结构再精准查数。",
                "result_summary": "打印 Agent 依次调用的 SQL 工具清单，并准确查出并回答 AC/DC 的专辑数量为 2。",
                "explain": [
                    {"target": "三步标准探查工具：list_tables → get_schema → run_select", "text": "先看有哪些表、再看相关表的列名和外键关系、最后才写 SQL 查询——这能极大减少大模型瞎猜列名（把 `ArtistId` 猜成 `artist_id`）导致的报错。"},
                    {"target": "只读安全护栏（正则禁止增删改）", "text": "在执行查询工具里用正则硬拦截 `INSERT`、`UPDATE`、`DELETE`、`DROP` 等写操作关键字，只允许 `SELECT` 放行。"},
                    {"target": "自动看报错自我纠错", "text": "如果模型第一条 SQL 写错语法或表名，工具把 SQLite 的错误信息原样返回给模型，Agent 看懂后会自动修正 SQL 重查一次。"},
                ],
                "modify": [
                    {"change": "给所有查询强制加上最大返回行数上限防止拉爆内存", "how": "在执行查询工具里对结果只取 `cursor.fetchmany(50)`，避免模型漏写 `LIMIT` 把几万行全拉进上下文。"},
                    {"change": "换成你自己的业务 SQLite 数据库", "how": "把建库脚本换成连接你自己的 `.db` 文件（强烈建议以只读模式打开）。"},
                ],
                "limits": "让模型自由生成 SQL 永远存在写错逻辑或慢查询风险：生产环境绝不能只靠正则拦写操作，必须配合数据库级只读账号、允许访问的表白名单、查询超时和强制行数限制；另外本地 9B 模型偶尔需要多轮纠错，耗时偏长。",
            },
            "sqlite-fixed-query": {
                "title": "打好数据地基：零大模型、纯参数化 SQL 查出所有待发货订单",
                "goal": "在把数据库交给 AI 之前，最靠谱的第一步是先把底层的纯 SQL 查询在无模型环境下跑通、验证数据无误。本案例故意不引任何 LangChain API，用标准库 `sqlite3` 演示最干净的参数化只读查询，作为后续封装工具和 NL→SQL 的基石。",
                "result_summary": "加载种子数据并执行参数化查询，在终端打印出所有待发货（`pending`）订单 ID 列表。",
                "explain": [
                    {"target": "先独立验证 SQL，再包装给 Agent", "text": "排查 AI 查库出错时，如果 SQL 本身有毛病会和模型问题搅成一团；把纯查询独立跑通，就能 100% 确认数据源和条件是对的。"},
                    {"target": "WHERE status = ? + ORDER BY id LIMIT 10", "text": "用 `?` 占位符杜绝注入风险，用 `ORDER BY` 固定顺序，用 `LIMIT 10` 防止大表查询一次吐出海量数据。"},
                    {"target": "try / finally 确保关闭连接", "text": "养成良好资源习惯，无论查询是否出错都能正确释放数据库连接。"},
                ],
                "modify": [
                    {"change": "把筛选条件改成查已发货（`'sent'`）订单", "how": "把参数元组 `('pending',)` 改成 `('sent',)` 即可。"},
                    {"change": "把这条查库逻辑封装成可给 Agent 调用的 `@tool`", "how": "继续参考紧邻的 `sqlite-order-tool` 案例，只需套一层 `@tool` 装饰器即可升级。"},
                ],
                "limits": "本例是纯固定 SQL 查询，不含任何自然语言理解或 Agent 逻辑；对接生产数据库时务必使用只读权限账号。",
            },
            "sqlite-order-tool": {
                "title": "把 SQLite 参数化查询封装成 @tool，不启动大模型直接本地单测工具",
                "goal": "写好一个给 Agent 用的查库工具后，每次改一行代码都去调大模型测试又慢又随机。在 LangChain 里，任何 `@tool` 对象都可以像普通函数一样直接调用 `find_orders.invoke({'sku': 'coffee'})`，不用连任何大模型就能毫秒级验证参数绑定和 SQL 结果。",
                "result_summary": "直接执行 `find_orders.invoke({'sku': 'coffee'})`，无需大模型即返回匹配的订单行列表。",
                "explain": [
                    {"target": "@tool 装饰器自动提取参数 Schema", "text": "把普通查询函数变成标准 LangChain 工具，自动记录工具名、英文/中文说明和参数类型校验，既能直接单测也能无缝传给 `create_agent`。"},
                    {"target": "tool.invoke({'sku': 'coffee'}) 脱离模型直接测试", "text": "开发工具时的最佳实践：先用 `.invoke({...})` 把边界参数、空结果、类型校验全部测绿，再挂到 Agent 上联调。"},
                    {"target": "工具内部坚持固定 SQL 模板 + 占位符", "text": "只把 `sku` 当作安全参数传进 `WHERE sku = ?`，绝不直接拼接字符串。"},
                ],
                "modify": [
                    {"change": "给工具增加一个可选参数 `limit: int = 5`", "how": "改函数签名为 `def find_orders(sku: str, limit: int = 5)`，并把 `limit` 作为第二个 `?` 参数传进 SQL。"},
                    {"change": "打印这个工具暴露给大模型的 JSON Schema 长什么样", "how": "运行 `print(find_orders.args_schema.model_json_schema())` 即可看到模型眼中的参数说明书。"},
                ],
                "limits": "本案例只验证工具本身的独立调用，尚未接入 Agent 对话循环；接入 Agent 的完整闭环见 `agent-sqlite-orders`。",
            },
            "stream-chat-tokens-gather": {
                "title": "流式逐字打印模型回复，同时用 AIMessageChunk 自动拼出完整消息对象",
                "goal": "开流式输出（`model.stream(...)`）时，屏幕上是实时一个字一个字蹦出来了，但循环结束后往往还需要把完整回答、Token 统计或工具调用元数据存进数据库。LangChain 的 `AIMessageChunk` 支持直接用 `+=` 累加，循环结束就能得到和普通 `invoke` 一模一样的完整消息对象。",
                "result_summary": "终端先实时逐段流式打印回复正文，结束后打印累加汇总好的完整字符串。",
                "explain": [
                    {"target": "for chunk in model.stream(...):", "text": "边从模型接收增量文本块边立刻 `print(..., end='', flush=True)`，让用户不到一秒就看到首字出现，不再干等。"},
                    {"target": "gathered = chunk if gathered is None else gathered + chunk", "text": "`AIMessageChunk` 重载了加号 `+`，不仅会自动拼接 `content` 文本，还会把分散在多个包里的 `usage_metadata`、工具调用片段自动合并完整。"},
                    {"target": "过滤空 chunk 避免无意义刷屏", "text": "不少模型（尤其是带思考链的本地模型）会在正文前后发若干空内容包；取出 `chunk.content` 先判非空再打印更干净。"},
                ],
                "modify": [
                    {"change": "在异步 FastAPI / asyncio 服务里改成异步流式", "how": "把 `for chunk in model.stream(...)` 换成 `async for chunk in model.astream(...)`。"},
                    {"change": "流式结束后读取汇总后的响应元数据", "how": "打印 `gathered.usage_metadata` 或 `gathered.response_metadata` 查看模型名和耗时信息。"},
                ],
                "limits": "不同厂商流式块里 `chunk.content` 的结构偶有差异（多模态或部分厂商可能是内容块列表而非纯字符串）；本地思考模型即使关掉 `think` 也可能夹杂空块，建议保持充足超时。",
            },
            "summarize-fixed-bullets": {
                "title": "把一段杂乱会议草稿，严格浓缩成“恰好 3 条”中文要点",
                "goal": "让大模型写总结时，哪怕你嘱咐“总结成 3 条”，它有时一高兴还是会吐出 4 条或 5 条，导致固定版式的周报卡片直接撑爆。本案例用 Pydantic 的 `list[str]` 加上 `@field_validator` 硬性锁死列表长度必须等于 3，精准输出恰好 3 行中文要点。",
                "result_summary": "输出恰好 3 行以 `- ` 开头的精炼中文会议要点，不多不少。",
                "explain": [
                    {"target": "class BulletSummary(BaseModel) + @field_validator('bullets')", "text": "在字段校验器里写明 `if len(v) != N_BULLETS: raise ValueError(...)`，一旦模型少写或多写一条，校验立刻拦住不让脏格式流入下游。"},
                    {"target": "Field(description='恰好 3 条中文要点，不要编号')", "text": "把条数要求和“不要自带 1. 2. 编号”直接写进 Schema 描述里，这样拿到列表后你自己统一拼 `- ` 前缀最整齐。"},
                    {"target": "改一个常量 N_BULLETS 就能复用", "text": "把条数抽成顶部常量 `N_BULLETS = 3`，以后产品经理改成 5 条要点只改一处数字即可。"},
                ],
                "modify": [
                    {"change": "把每条要点的字数也限制在 30 字以内", "how": "在 `@field_validator` 里加检查 `if any(len(x) > 30 for x in v): raise ValueError('单条过长')`。"},
                    {"change": "总结几万字的超长会议逐字稿", "how": "先用文本切分器按段切开，逐段提炼小摘要，最后再把所有小摘要合并跑一次本案例提炼出最终 3 条。"},
                ],
                "limits": "本例适合短中篇草稿直接一次提炼；摘要本身可能改写原句措辞，对数字、日期、人名等关键事实仍建议人工复核。",
            },
            "trim-then-ask": {
                "title": "对话太长快超上下文预算？先用 trim_messages 裁剪历史再发给模型",
                "goal": "多轮聊了五六十轮之后，把全部历史原封不动发给模型既费钱又容易超上下文长度报错，模型注意力还会被旧废话分散。用 LangChain 内置的 `trim_messages` 可以像滑动窗口一样只留“系统提示词 + 最近几轮有效对话”，同时保证不把第一条系统指令裁掉。",
                "result_summary": "打印裁剪前后的消息条数与类型对比，随后把瘦身后的消息列表发给本地模型并拿到准确回答。",
                "explain": [
                    {"target": "strategy='last' + include_system=True", "text": "`strategy='last'` 优先保留最近聊的几轮（丢弃最古老的闲聊）；`include_system=True` 确保最开头定基调的 `SystemMessage` 永远受保护不会被裁掉。"},
                    {"target": "start_on='human' 保证对话开头合法", "text": "很多大模型要求裁剪后的第一条非系统消息必须是用户发问（`HumanMessage`），不能以孤零零的 `AIMessage` 开头；开启 `start_on='human'` 会自动帮你在合法边界落刀。"},
                    {"target": "token_counter=len 按条数快速裁剪（也可换真实 Token 计数）", "text": "演示用 `len` 按消息条数控制窗口大小，简单零依赖；线上精打细算时可以换成模型自带的真实 Token 计数函数。"},
                ],
                "modify": [
                    {"change": "按真实 Token 预算（如最多 2000 tokens）而不是消息条数裁剪", "how": "把 `token_counter=len` 换成 `token_counter=model`（或 `tiktoken` 计数函数），把 `max_tokens` 设成 `2000`。"},
                    {"change": "放宽窗口多保留几轮历史", "how": "调大 `trim_messages(..., max_tokens=...)` 的上限值即可。"},
                ],
                "limits": "用 `len` 计数只看消息条数、不看单条消息有多长（一条 5000 字长文也只算 1）；另外如果历史里夹杂工具调用，裁剪时要留意不能把 `AIMessage(tool_calls)` 和紧随其后的 `ToolMessage` 拆散，否则很多接口会报 400 错误。",
            },
            "weather-tool-agent": {
                "title": "给 Agent 挂上第一个本地工具（get_weather），跑通“模型自己查天气再回答”",
                "goal": "从“纯聊天”迈向“真正能干活的 Agent”，最关键的一步就是给模型配工具。本案例把一个简单的查天气函数 `get_weather(city: str)` 挂进 `create_agent`，让你亲眼看到模型怎么先决定调工具、拿到结果后再写成自然回答。",
                "result_summary": "询问指定城市天气时，Agent 自动调用 `get_weather` 并把工具返回的天气信息融合进最终答复。",
                "explain": [
                    {"target": "create_agent(model=..., tools=[get_weather])", "text": "只需把写好类型注解和 docstring 的函数放进 `tools` 列表，LangChain 会自动生成工具定义并在底层循环里接管工具执行。"},
                    {"target": "模型决定“要不要调、传什么参数”", "text": "你不用写正则去提取用户问的是哪个城市——模型读懂问题后会自动抽出城市名填进 `city` 参数发给工具。"},
                    {"target": "两轮闭环全自动完成", "text": "内部实际走了两步：第 1 步模型输出“我要调 get_weather”；第 2 步框架执行函数把结果喂回模型，模型据此写出最终人话回答。"},
                ],
                "modify": [
                    {"change": "把固定晴天文案换成真实天气接口", "how": "在 `get_weather` 函数内部用 `httpx.get(...)` 请求真实气象 API 并返回温度和天气状况字符串。"},
                    {"change": "给工具加上更明确的系统规则（比如必须用中文播报）", "how": "在 `create_agent` 里传入 `system_prompt='你是中文天气播报员，调用工具后用一句简洁中文汇报天气。'`。"},
                ],
                "limits": "需要底层聊天模型支持原生 Tool Calling；演示工具返回的是固定文案，不代表真实实时气象数据。",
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

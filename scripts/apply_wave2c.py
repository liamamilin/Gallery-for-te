#!/usr/bin/env python3
"""Wave 2C content upgrade: crewai, dspy, smolagents, chromadb (35 cases)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "agent-workflows/crewai": {
        "taxonomy": [
            {
                "id": "crews",
                "name": "组建第一个 AI 协作小队（Crew 入门）",
                "description": "把多位分工明确的 AI 成员和任务单装进一个 `Crew`，一键 `kickoff()` 跑完并读出结果与 Token 用量。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["sequential", "两人接力顺序协作"],
                    ["output", "启动并拆解返回结果"],
                ],
            },
            {
                "id": "agents",
                "name": "给 AI 成员定人设与职责（角色三要素）",
                "description": "用角色（role）、目标（goal）和履历背景（backstory）把泛泛的大模型塑造成说话地道、守规矩的专职顾问。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["persona", "塑造专职顾问人设"],
                ],
            },
            {
                "id": "tasks",
                "name": "把上游任务产出精准传给下游",
                "description": "用 `Task.context` 显式把前一个成员抽出的事实资料递给下一个成员做总结，避免凭空发挥。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["context", "跨任务传递上下文"],
                ],
            },
            {
                "id": "process",
                "name": "经理自动分派任务的层级模式",
                "description": "启用 `Process.hierarchical` 并指定经理模型，让 AI 经理自己把任务拆派给最合适的专职成员。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["hierarchical", "经理委派层级模式"],
                ],
            },
            {
                "id": "tools",
                "name": "给小队成员配外部查询工具",
                "description": "用 `@tool` 或 `BaseTool` 把本地知识表包装成可调用工具，让客服成员先查资料再作答。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["custom", "自定义业务查询工具"],
                ],
            },
            {
                "id": "flows",
                "name": "事件驱动流程编排（Flow）",
                "description": "用 `@start` 和 `@listen` 按步骤触发状态流转，把确定性 Python 代码和 AI 小队自然拼在一起。",
                "color": "lime",
                "kind": "outcome",
                "groups": [
                    ["basic", "状态传递与内嵌小队"],
                ],
            },
            {
                "id": "common",
                "name": "接本地模型、集中配置与开启记忆",
                "description": "通过 OpenAI 兼容端点接本机 Ollama、用字典集中管理人设配置，以及给小队打开记忆功能。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["models", "对接本机 Ollama 兼容口"],
                    ["config", "字典集中配置与开启记忆"],
                ],
            },
        ],
        "cases": {
            "agent-role-goal-backstory": {
                "title": "用“角色 + 目标 + 背景履历”三要素，塑造一位接地气的家常菜顾问",
                "goal": "CrewAI 最大的特色是“像招团队一样写提示词”：不用堆砌晦涩的指令模板，而是给每个 `Agent` 写清 `role`（职位）、`goal`（KPI）和 `backstory`（工作经历）。本案例把这三项填扎实，让它根据鸡蛋、西红柿、葱给出普通厨房 20 分钟能做完的家常菜方案。",
                "result_summary": "打印顾问的角色设定字段，并输出一道 20 分钟内可完成的家常菜名及三步实操步骤。",
                "explain": [
                    {"target": "role / goal / backstory（人设三元组）", "text": "CrewAI 会自动把这三个字段拼成系统提示词——`role` 定身份、`goal` 定交付标准、`backstory` 决定语气与取舍（例如“在社区食堂带教十年、拒绝花哨摆盘”会直接抑制模型写繁琐西餐步骤）。"},
                    {"target": "Task(description=..., expected_output=...)", "text": "任务单既要写清“做什么”，也要在 `expected_output` 里写明“交卷长什么样”（菜名 + 三步步骤），这样输出格式才稳。"},
                    {"target": "verbose=False 控制终端安静输出", "text": "本地调试看思考过程可开 `verbose=True`，嵌入脚本或生产服务时关掉能让输出更干净。"},
                ],
                "modify": [
                    {"change": "把家常菜顾问改成“严苛的简历修改顾问”", "how": "把 `role`、`goal`、`backstory` 换成对应招聘总监人设，再改 `Task.description` 里的输入内容即可。"},
                    {"change": "限制单次任务最多思考步数防止跑偏", "how": "在 `Agent(...)` 里加上 `max_iter=3`。"},
                ],
                "limits": "人设提示词属于软约束，遇到参数较小的本地模型时偶尔仍会多说废话或偏离三步格式；如果下游代码强依赖固定 JSON 结构，建议配合 `Task(..., output_pydantic=...)`。",
            },
            "crew-kickoff-output": {
                "title": "启动 Crew 后，拆解 kickoff() 返回的最终文本、分任务产出与 Token 用量",
                "goal": "调用 `crew.kickoff()` 后拿到的不是一个普通字符串，而是一个包含丰富信息的 `CrewOutput` 对象。本案例带你认清最常用的三个属性：`raw`（最终文本）、`tasks_output`（每个环节各自的交卷内容）和 `token_usage`（花费统计）。",
                "result_summary": "结构化打印 `CrewOutput` 类型、最终标语文本 `raw`、逐任务输出列表及 Token 用量统计。",
                "explain": [
                    {"target": "result.raw（最终成品文本）", "text": "最后一个任务交出来的纯文本结果，日常直接展示给用户或落盘保存时用它最顺手。"},
                    {"target": "result.tasks_output（全过程留痕）", "text": "一个列表，按顺序保存着小队里**每一个** `Task` 各自产出的中间稿；多成员接力时，想排查是哪个环节写偏了就靠它。"},
                    {"target": "result.token_usage（成本账单）", "text": "记录本次小队运行总共消耗了多少输入/输出 Token，方便上线前做成本核算与预算监控。"},
                ],
                "modify": [
                    {"change": "把单任务标语直接转成 Pydantic 结构化对象", "how": "给 `Task` 传入 `output_pydantic=SloganModel`，运行后直接读 `result.pydantic` 即可拿到校验好的对象。"},
                    {"change": "往任务模板里动态传入产品名变量", "how": "在 `Task.description` 里写 `{product}`，启动时传 `crew.kickoff(inputs={'product': '降噪耳机'})`。"},
                ],
                "limits": "`token_usage` 依赖底层模型接口是否如实上报用量字段，部分本地推理后端或中转代理上报的数值可能为 0 或近似估算值。",
            },
            "custom-tool-search": {
                "title": "用 @tool 与 BaseTool 给客服 Agent 挂上本地知识查询工具",
                "goal": "光靠角色设定，客服 Agent 依然不知道你家店铺“几天能退货、满多少包邮”。CrewAI 提供两种写工具的方法：简单的函数直接加 `@tool` 装饰器，需要严格参数校验的复杂工具则继承 `BaseTool` 配 Pydantic 参数类。本案例演示客服先查表再回答退货期限。",
                "result_summary": "客服 Agent 收到退货提问后自动调用本地检索工具，查出“7 日内可退货，需保留吊牌”并生成中文答复。",
                "explain": [
                    {"target": "@tool 装饰器（轻量快捷）", "text": "适合 1–2 个简单参数的小工具：写个普通 Python 函数加上 `@tool('工具名')` 和清晰的 docstring，直接塞进 `Agent(..., tools=[...])` 即可。"},
                    {"target": "继承 BaseTool + args_schema（企业级严谨）", "text": "当工具需要复杂字段校验、复用数据库连接或保持内部状态时，继承 `BaseTool` 并指定 Pydantic `args_schema` 更规范。"},
                    {"target": "把工具绑在 Agent 或 Task 上均可", "text": "绑在 `Agent` 上表示这个成员随时能用；绑在某个 `Task` 上则表示只有做这一项任务时才临时赋予该工具。"},
                ],
                "modify": [
                    {"change": "把本地字典 `CATALOG` 换成真实数据库或文档检索", "how": "在工具内部替换成 `sqlite3` 参数化查询或向量库 `similarity_search`。"},
                    {"change": "查不到关键词时引导客服回复“请转人工”", "how": "在工具找不到匹配键时明确返回 `'未查到相关政策，请告知用户转接人工客服'`。"},
                ],
                "limits": "工具能否稳定触发高度依赖底座模型的函数调用能力；本地 9B 级小模型偶尔会跳过工具直接瞎答，此时可简化工具描述、调低 `temperature` 或提高 `max_iter`。",
            },
            "first-sequential-crew": {
                "title": "两位 AI 成员顺序接力写短文：研究员列要点 → 作家改写成 120 字短文",
                "goal": "与其让一个大模型一口气既调研又润色（往往顾头不顾尾），CrewAI 鼓励把工作拆给两个专职角色按流水线交接（`Process.sequential`）：第一位“素材研究员”只管列事实要点，第二位“作家”接过要点写成不超过 120 字的流畅中文短文。",
                "result_summary": "两名成员按顺序接力完成各自任务，终端打印作家交出的最终中文短文（`CrewOutput.raw`）。",
                "explain": [
                    {"target": "Process.sequential（默认流水线模式）", "text": "任务严格按照 `tasks=[task1, task2]` 的列表顺序依次执行，前一个任务的产出默认会自动作为背景上下文递给下一个任务。"},
                    {"target": "把“找素材”和“写文风”拆给两个 Agent", "text": "研究员只管精准提炼事实、不胡编出处；作家专注把干巴巴的要点写顺畅并控字数，分工后成稿质量明显更稳。"},
                    {"target": "Crew(agents=[...], tasks=[...], process=Process.sequential)", "text": "把人（`agents`）和事（`tasks`）装进同一个小队对象，一行 `crew.kickoff()` 自动完成全部交接。"},
                ],
                "modify": [
                    {"change": "在末尾再加第三位“事实校对员”检查字数与错别字", "how": "新建 `editor` Agent 和 `review_task` Task，追加进 `agents` 和 `tasks` 列表末尾即可。"},
                    {"change": "想看到研究员列出的原始要点中间稿", "how": "打印 `result.tasks_output[0].raw` 就能看到第一步的交接内容。"},
                ],
                "limits": "顺序小队每个任务至少消耗一次大模型调用，成员越多耗时越长；本地小模型偶尔仍会超出“120 字以内”的字数约束。",
            },
            "hierarchical-manager": {
                "title": "启用层级模式（Process.hierarchical）：让 AI 经理自己把活派给手下干",
                "goal": "当任务步骤不是死板的一二三，而是希望有一位“项目经理”统筹全局、看情况把“数据简述”派给分析师、把“起标题”派给文案，最后由经理验收汇总时，就把流程切换成 `Process.hierarchical` 并配置 `manager_llm`。",
                "result_summary": "经理模型统筹协调手下两位专职 Agent 完成“数据简述”和“起标题”任务，终端打印最终成品。",
                "explain": [
                    {"target": "process=Process.hierarchical + manager_llm=llm", "text": "开启层级模式后，CrewAI 会自动生成一位内置的“经理 Agent”，由你指定的 `manager_llm` 驱动，负责读任务单、挑人派活和审验收。"},
                    {"target": "工人 Agent 专注各自专长", "text": "每位手下的 `role` 和 `goal` 写得越清晰，经理就越能准确判断“这活该派给谁，而不是全自己硬干”。"},
                    {"target": "何时用顺序模式 vs 层级模式", "text": "流程固定明确时用 `sequential`（省钱、快、稳）；需要动态统筹、反复打回返工时才上 `hierarchical`。"},
                ],
                "modify": [
                    {"change": "给经理配一个更强的旗舰模型，手下用便宜快模型", "how": "把 `manager_llm` 设为更强的云端大模型，而 `analyst` / `writer` 仍绑定本机轻量模型，性价比最高。"},
                    {"change": "自定义经理的性格与验收标准", "how": "不传 `manager_llm`，而是自己显式建一个 `manager_agent=Agent(...)` 传给 `Crew`（注意经理本身不能配工具）。"},
                ],
                "limits": "层级模式因为经理要来回派单、审核，Token 消耗和总耗时通常比顺序模式高出数倍；本地小参数模型做经理时容易出现委派格式出错，建议优先用强模型担任经理。",
            },
            "llm-ollama-openai-compat": {
                "title": "经 OpenAI 兼容接口（/v1）把 CrewAI 接到本机 Ollama 免费跑",
                "goal": "很多初学者跑 CrewAI 第一关就卡在“默认要配 `OPENAI_API_KEY` 花钱”。其实只要在初始化 `LLM` 时把 `base_url` 指向本机 Ollama 的 `/v1` 兼容端点，就能零费用在本机离线跑通全部 CrewAI 功能。",
                "result_summary": "成功连上本机 Ollama `/v1` 端点，打印所用模型名、`base_url` 以及带 `[OLLAMA-COMPAT]` 结尾的中文确认句。",
                "explain": [
                    {"target": "base_url='http://127.0.0.1:11434/v1'", "text": "Ollama 原生提供了和 OpenAI 一模一样的 `/v1` 聊天接口，把 `base_url` 改过去后，CrewAI 就能无缝复用成熟的 OpenAI 协议通路。"},
                    {"target": "把 llm 显式传给每个 Agent(..., llm=llm)", "text": "显式绑定后不再依赖全局默认的 OpenAI GPT-4，避免一运行就报错缺 `OPENAI_API_KEY`。"},
                    {"target": "不要乱塞非标准参数（如 think=）", "text": "走 OpenAI 兼容口时，如果把 Ollama 原生独有字段直接硬塞进 `additional_params`，OpenAI SDK 校验可能会直接报错，应保持标准参数。"},
                ],
                "modify": [
                    {"change": "切换到 DeepSeek、硅基流动或内网 vLLM 服务", "how": "把 `base_url`、`api_key` 和 `model` 换成对应服务商的 `/v1` 地址、密钥与模型名即可。"},
                    {"change": "让写文案的成员更有创意、审稿成员更严谨", "how": "构造两个不同温度的实例：`llm_creative = openai_compat_llm(temperature=0.8)` 和 `llm_strict = openai_compat_llm(temperature=0.1)` 分别绑给不同 Agent。"},
                ],
                "limits": "不同版本 CrewAI / LiteLLM 对 Ollama 兼容层的参数透传细节偶有差异；使用本机模型前请确认 `ollama serve` 正在运行且已 `ollama pull` 对应模型。",
            },
            "memory-crew": {
                "title": "打开 Crew(memory=True) 并接本机嵌入模型，让小队记住上下文整理会议行动项",
                "goal": "默认 Crew 跑完就忘，想让小队在任务之间记住短期上下文和实体信息，只需在 `Crew` 上打开 `memory=True` 并指定一个本机 Ollama 嵌入模型（`embedder`），不用依赖云端 OpenAI Embeddings 也能启用记忆能力。",
                "result_summary": "在开启 `memory=True` 与本机 `nomic-embed-text` 嵌入配置下，把会议口述整理成两条清晰编号的行动项。",
                "explain": [
                    {"target": "Crew(..., memory=True, embedder={...})", "text": "开启 `memory=True` 后，CrewAI 会在后台把过程信息向量化存进本地存储；如果不手动配 `embedder`，它会默认找 OpenAI 嵌入接口导致缺 Key 报错，所以显式指向本机 Ollama 非常关键。"},
                    {"target": "provider='ollama' + nomic-embed-text:latest", "text": "告诉记忆模块用本机 Ollama 的轻量嵌入模型来做向量化，全程数据不出本机。"},
                    {"target": "缺依赖时诚实降级排查", "text": "记忆底层依赖本地向量库（如 ChromaDB）和已拉取的嵌入模型，环境不齐时会给出清晰报错提示，方便按需补装。"},
                ],
                "modify": [
                    {"change": "更换成支持中文效果更好的本机嵌入模型（如 bge-m3）", "how": "先 `ollama pull bge-m3`，再把 `embedder['config']['model']` 改成 `'bge-m3'`。"},
                    {"change": "多次运行后清空旧记忆重新开始", "how": "使用命令行 `crewai reset-memories --all` 或清理本地记忆存储目录。"},
                ],
                "limits": "开启记忆会额外增加向量嵌入和检索的耗时，且强依赖匹配的嵌入模型与本地向量库版本；如果只是简单单次任务，不必强行开启 `memory=True`。",
            },
            "simple-flow-state": {
                "title": "用 CrewAI Flow（@start → @listen）串起“确定性代码步骤 + AI 小队”",
                "goal": "真实应用不可能全靠 AI 自由发挥：往往前半段是确定的 Python 逻辑（比如从数据库选出一个城市写进状态），后半段才交给 AI 小队去写城市趣闻。CrewAI 的 `Flow` 就像事件驱动的骨架，用 `@start()` 和 `@listen()` 把普通代码和 `Crew` 丝滑粘合起来。",
                "result_summary": "`@start` 选定“杭州”并写入 `self.state`，`@listen` 自动触发内嵌 Crew 写出杭州趣闻并回写状态，最终打印完整状态字典。",
                "explain": [
                    {"target": "@start() 与 @listen(pick_city)（事件链）", "text": "标了 `@start()` 的方法最先自动跑；标了 `@listen(pick_city)` 的方法会在 `pick_city` 跑完瞬间自动接棒，而且直接收到上一步的返回值。"},
                    {"target": "self.state 共享状态容器", "text": "整个 Flow 的所有步骤都能读写 `self.state`（比如把 `city` 和生成的 `fact` 都存进去），跑完后直接检查 `flow.state` 就能拿到全部结构化结果。"},
                    {"target": "代码管确定性、Crew 管创造性", "text": "把查库、权限判断、条件分岔放进普通 Python Flow 方法里稳如磐石，只在真正需要语言生成的那一步才调用 `Crew.kickoff()`。"},
                ],
                "modify": [
                    {"change": "把 `self.state` 升级成带类型校验的 Pydantic 状态模型", "how": "定义 `class CityState(BaseModel): city: str = ''; fact: str = ''`，类声明写成 `class CityFactFlow(Flow[CityState]):`。"},
                    {"change": "根据不同城市走不同处理分支", "how": "结合 `@router(...)` 装饰器返回分支名，再用 `@listen('分支名')` 分别处理。"},
                ],
                "limits": "Flow 本身是面向编排的状态机框架，如果只是单个简单线性问答直接用 `Crew` 更轻；多步复杂分支、异步并发时再引入 `Flow` 价值最大。",
            },
            "task-context-chain": {
                "title": "用 Task.context 显式把上游抽取的事实清单，精准递给下游做总结",
                "goal": "在一个包含多个任务的团队里，如果第 3 步需要同时参考第 1 步和第 2 步的产出，或者你希望下游“只准根据上游抽出来的事实写一句话、绝不许自己瞎添料”，就应该用 `Task(..., context=[extract_task])` 把依赖关系明明白白绑死。",
                "result_summary": "先打印上游抽取员提炼出的事实短语，再打印下游总结员严格依据该 `context` 写出的中文结论。",
                "explain": [
                    {"target": "context=[extract_task] 显式声明数据依赖", "text": "明确告诉 CrewAI：执行总结任务时，把 `extract_task` 的输出打包成参考上下文喂给总结员，即使中间隔了其他任务也不会丢。"},
                    {"target": "上游只抽不扩写，下游只据实总结", "text": "把“抽取事实”和“语言润色”切分成两张任务单，可以有效降低大模型一边总结一边自由编造信息的风险。"},
                    {"target": "支持同时传入多个上游任务", "text": "`context` 是个列表，可以写成 `context=[task_a, task_b]`，让汇总员一次看齐多份前置报告再下结论。"},
                ],
                "modify": [
                    {"change": "把多个并行调研任务的结果汇给一个总编", "how": "把两个调研任务都设 `async_execution=True`，再把总编任务的 `context` 设为 `[research_1, research_2]`。"},
                    {"change": "同时把上游原始抽取结果存盘留证", "how": "给 `extract_task` 加上 `output_file='extracted.txt'`，运行完会自动落盘。"},
                ],
                "limits": "`Task.context` 本质上是把上游文本拼进下游提示词里，模型依然有一定概率漏掉某个细节；重要约束（如必须包含某关键词）应在下游 `description` 中再次强调。",
            },
            "yaml-style-config": {
                "title": "把 Agent 人设和任务单抽成集中配置字典（对齐真实项目 YAML/JSONC 管理方式）",
                "goal": "真实业务项目里往往有七八个 Agent 和十几段很长的提示词，全硬编码在 Python 代码里改一句文案都得翻半天代码。CrewAI 支持直接把配置字典传给 `Agent(config=AGENT_CONFIG)`，轻松把提示词文本和 Python 业务逻辑彻底分离。",
                "result_summary": "打印从 `AGENT_CONFIG` 解析出的 `role` 字段，并启动小队输出不超过 40 字的中文产品卖点介绍。",
                "explain": [
                    {"target": "Agent(config=AGENT_CONFIG, llm=llm)", "text": "不用把 `role`、`goal`、`backstory` 一个个手写进构造函数，直接把字典（或从 `.yaml` / `.json` 文件加载出来的配置）整包传给 `config=` 即可自动映射。"},
                    {"target": "提示词与代码解耦，非程序员也能改文案", "text": "把配置放到独立的配置文件里后，产品或运营同学可以直接调优提示词和角色设定，不用动一行 Python 代码。"},
                    {"target": "同一套代码加载多套配置字典", "text": "换一份配置文件就能把“电商卖点小队”秒变成“公众号标题小队”，复用率极高。"},
                ],
                "modify": [
                    {"change": "改成从真实的 `agents.yaml` 文件加载配置", "how": "用 `yaml.safe_load(Path('agents.yaml').read_text(encoding='utf-8'))['copywriter']` 替换代码里的 `AGENT_CONFIG` 字典。"},
                    {"change": "把 `Task` 的描述和期望输出也收进配置字典", "how": "同样新建 `TASK_CONFIG = {'description': ..., 'expected_output': ...}`，传给 `Task(config=TASK_CONFIG, agent=agent)`。"},
                ],
                "limits": "本案例用内存字典演示配置分离思路，不包含 `crewai create crew` 生成的完整多目录工程脚手架；注意配置文件里的键名必须与 CrewAI 参数名严格拼写一致。",
            },
        },
    },
    "agent-workflows/dspy": {
        "taxonomy": [
            {
                "id": "signatures",
                "name": "用“输入→输出声明”替代手写提示词（Signature）",
                "description": "不用反复打磨长篇大论的 Prompt 模板，只需声明输入和输出字段，交给 `dspy.Predict` 自动生成并解析结果。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["basic", "最简声明式问答"],
                    ["fields", "一次抽取多个结构化字段"],
                ],
            },
            {
                "id": "modules",
                "name": "像搭乐高一样串联多个预测步骤（Module）",
                "description": "继承 `dspy.Module` 把“先意图分类 → 再草拟回复”组合成一个可复用、可整体自动优化的程序模块。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["compose", "两段式业务管道"],
                ],
            },
            {
                "id": "reasoning",
                "name": "让模型逐步推理、调工具与按评分重试",
                "description": "一行切换成思维链（ChainOfThought）、带工具循环的 ReAct 助手，以及用 `Refine` 按打分规则自动重试达标。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["cot", "先写推导再给答案（CoT）"],
                    ["react", "边思考边调工具（ReAct）"],
                    ["refine", "按评分自动重试（Refine）"],
                ],
            },
            {
                "id": "optimize",
                "name": "用少量样例自动编译优化提示词（Bootstrap）",
                "description": "给 4 条带标准答案的小样本和一个评分函数，让 `BootstrapFewShot` 自动挑出最有效的示范样例塞进模块。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["bootstrap", "小样本自动编译示范"],
                ],
            },
            {
                "id": "rag",
                "name": "先检索资料再据实作答（DSPy 版 RAG）",
                "description": "先从本地文档里挑出相关片段作为 `context` 输入，再用思维链模块基于上下文给出可核对的答案。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["basic", "检索片段后生成答案"],
                ],
            },
            {
                "id": "common",
                "name": "接本机 Ollama 大模型基础配置",
                "description": "用 `dspy.LM` 配好本机 Ollama 的 OpenAI 兼容端点，并跑一次最短调用确认通路畅通。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["models", "配置本机 Ollama 模型"],
                ],
            },
        ],
        "cases": {
            "bootstrap-fewshot-optimize": {
                "title": "给 4 条标注样例，让 BootstrapFewShot 自动编译挑出最佳示范（免手调 Prompt）",
                "goal": "传统调 Prompt 靠人工玄学改字眼；DSPy 的核心理念是“写程序 + 给样例 + 定评分标准，让编译器自动优化”。本案例只准备 4 条情感分类标注样例和一个简单的对错判断函数 `metric`，让 `BootstrapFewShot` 自动跑出有效示范（demos）并装进模型。",
                "result_summary": "编译完成后对新评论预测情感倾向，并打印编译出的 `demos` 示范条数。",
                "explain": [
                    {"target": "dspy.Example(...).with_inputs('review')", "text": "构造带标准答案的训练样本，并用 `.with_inputs(...)` 标明哪个字段是输入、剩下的就是期望模型答对的标准输出。"},
                    {"target": "def metric(example, pred, trace=None) -> bool", "text": "你定下的“阅卷标准”——只有模型在训练样本上跑出符合 `metric` 的结果，这条成功示范才会被 `BootstrapFewShot` 挑中留下来。"},
                    {"target": "optimizer.compile(student, trainset=...) 自动装入 demos", "text": "编译会返回一个强化后的新程序（里面自动填好了筛选出的 few-shot 示范样例），之后正常调用它就行，还能用 `.save()` 保存到文件复用。"},
                ],
                "modify": [
                    {"change": "把编译好的优化程序存盘，下次直接加载不用重跑编译", "how": "编译完调用 `compiled.save('sentiment_opt.json')`，下次新建模块后 `prog.load('sentiment_opt.json')`。"},
                    {"change": "控制最多塞入多少条自动生成的示范样例", "how": "初始化时传 `BootstrapFewShot(metric=metric, max_bootstrapped_demos=3)`。"},
                ],
                "limits": "编译过程会反复调用大模型跑训练集，本地小模型上耗时较长且若样本太难可能筛不出足够通过 `metric` 的轨迹；生产级优化通常需要 20–50 条以上高质量标注集。",
            },
            "chain-of-thought-math": {
                "title": "一行代码升级成思维链（ChainOfThought）：先写推导过程再给折扣算术答案",
                "goal": "直接让大模型一口气报出“48 元打八折再减 5 元等于多少”，小模型经常心算出错。在 DSPy 里你不需要改任何提示词，只需把 `dspy.Predict(MathQA)` 换成 `dspy.ChainOfThought(MathQA)`，它会自动多加一个 `reasoning` 字段逼着模型先一步步算再交卷。",
                "result_summary": "先打印模型的逐步计算推理过程（`reasoning`），再打印最终应付金额（`answer`）。",
                "explain": [
                    {"target": "dspy.ChainOfThought(MathQA) 零改写升级", "text": "复用完全一样的 `MathQA` 签名定义，DSPy 自动在输出里注入 `reasoning` 字段，让模型先写出“48 × 0.8 = 38.4，38.4 - 5 = 33.4”再填 `answer`。"},
                    {"target": "result.reasoning 与 result.answer 分开取用", "text": "推理草稿和最终答案天然分属两个属性——业务代码直接拿干净的 `result.answer`，排错时再翻 `result.reasoning` 看模型哪一步算歪了。"},
                    {"target": "从“调提示词”变成“换推理策略模块”", "text": "同样一个 `Signature`，你可以随意在 `Predict`（快）、`ChainOfThought`（准）、`Refine`（带重试）之间一键切换对比效果。"},
                ],
                "modify": [
                    {"change": "让最终答案直接解析成 Python `float` 数字类型", "how": "把签名里的 `answer: str` 改成 `answer: float = dspy.OutputField(desc='最终应付金额数字')`。"},
                    {"change": "对比不加思维链时的表现差异", "how": "把 `dspy.ChainOfThought(MathQA)` 临时改回 `dspy.Predict(MathQA)` 跑同一道题对比准确率。"},
                ],
                "limits": "加上思维链会输出更多推理文字，延迟和 Token 消耗比普通 `Predict` 高；对于高精度财务计算，仍建议交给 Python 计算器工具执行而不是纯靠语言模型心算。",
            },
            "configure-ollama-lm": {
                "title": "配置 dspy.LM 接入本机 Ollama 兼容接口并跑一次冒烟验证",
                "goal": "使用 DSPy 的第一步是告诉它“用哪个大模型”。本案例演示如何通过 `dspy.LM` 配好本机 Ollama 的 OpenAI 兼容地址、密钥占位符和模型名，再用 `dspy.configure(lm=lm)` 设为全局默认，最后跑一次简短预测确认通道畅通。",
                "result_summary": "打印生效的 `api_base`、`model` 名称以及一次冒烟问答的返回结果。",
                "explain": [
                    {"target": "dspy.LM('openai/<model>', api_base=..., api_key=...)", "text": "DSPy 底层借助 LiteLLM 路由，给本机 Ollama `/v1` 兼容端点加上 `openai/` 前缀即可按标准 OpenAI 协议通信。"},
                    {"target": "dspy.configure(lm=lm) 一次全局生效", "text": "配置一次之后，后面所有 `Predict`、`ChainOfThought`、`ReAct` 模块都会自动使用这个模型，不用每个模块重复传参。"},
                    {"target": "局部临时切换另一个模型（with dspy.context）", "text": "如果某个难题想临时借用更强的大模型，用 `with dspy.context(lm=strong_lm):` 包住那几行即可，不影响全局默认设置。"},
                ],
                "modify": [
                    {"change": "通过环境变量一键切换另一个本地模型测试", "how": "运行前在终端执行 `export DSPY_MODEL=openai/qwen2.5:7b` 再跑脚本。"},
                    {"change": "查看刚才发给大模型的底层真实提示词长什么样", "how": "在预测完成后加一句 `dspy.inspect_history(n=1)`，DSPy 会把完整发送给模型的原始 Prompt 和回复打印出来。"},
                ],
                "limits": "需要本机 Ollama 正在 11434 端口运行且已下载目标模型；不同版本的 DSPy / LiteLLM 对路由前缀和缓存行为略有差异。",
            },
            "custom-signature-fields": {
                "title": "用一个多字段 Signature，一次性从客服工单里抽出类别、紧急度与摘要",
                "goal": "当你需要从一段文字里同时提取 3 个以上字段时，传统做法要手写很长的格式要求再去拆字符串。在 DSPy 里只需写一个继承 `dspy.Signature` 的类，列出 `category`、`urgency`、`summary` 三个 `OutputField`，一次 `Predict` 调用就能全部填齐并直接点属性取值。",
                "result_summary": "对一条客服工单原文一次性提取并打印 `category`（类别）、`urgency`（紧急度）和一句话中文 `summary`。",
                "explain": [
                    {"target": "类 docstring + Field(desc=...) 就是任务说明书", "text": "DSPy 会把类的文档字符串当作整体任务说明，把每个字段的 `desc` 拼成清晰的字段定义，你只需关注“要什么数据”，不用操心怎么写排版格式。"},
                    {"target": "一次模型调用填齐多个输出字段", "text": "比拆成 3 次分别问类别、问紧急度、问摘要省了三分之二的延迟和费用，而且字段之间语义一致。"},
                    {"target": "直接通过 result.category / result.urgency 读取", "text": "返回值是结构化的 `Prediction` 对象，不用自己写正则表达式切分回复文本。"},
                ],
                "modify": [
                    {"change": "把类别和紧急度收紧成严格封闭枚举", "how": "导入 `from typing import Literal`，把 `category: str` 改成 `category: Literal['退款', '物流', '账号', '其他']`。"},
                    {"change": "把 `Predict` 换成 `ChainOfThought` 提高复杂工单判断准确度", "how": "只需把 `dspy.Predict(TicketExtract)` 改成 `dspy.ChainOfThought(TicketExtract)`，签名类一行不用改。"},
                ],
                "limits": "当字段类型只写成 `str` 时，`desc` 里的取值列表只是软提示，模型偶尔可能写出范围外的词；对格式要求极严的线上入库链路，应改用 `Literal` 类型注解或在调用后加代码校验。",
            },
            "first-predict-qa": {
                "title": "用最简 Signature + Predict 跑通你的第一个 DSPy 问答程序",
                "goal": "刚打开 DSPy 容易被“签名（Signature）”、“模块（Module）”、“编译器”这些学术词绕晕。其实最简用法极其直观：把 `Signature` 当成函数签名（输入 `question`，输出 `answer`），丢给 `dspy.Predict` 就能像调普通 Python 函数一样完成问答。",
                "result_summary": "向 `BasicQA` 提问“巴黎是哪个国家的首都？”，打印结构化的 `result.answer` 中文事实答案。",
                "explain": [
                    {"target": "class BasicQA(dspy.Signature)（声明输入与输出）", "text": "只声明“我要喂给它一个 `question`，希望它吐出一个 `answer`”，不写死任何厂商专属的提示词模板，换模型时迁移极轻松。"},
                    {"target": "qa = dspy.Predict(BasicQA)（最轻量的执行器）", "text": "`Predict` 是 DSPy 里最基础的积木：把签名翻译成给底层大模型的请求，再把回复精准解析回 `result.answer`。"},
                    {"target": "也可以用单行简写快速原型", "text": "临时做小实验时，连类都不用建，直接写 `dspy.Predict('question -> answer')` 就能立刻跑。"},
                ],
                "modify": [
                    {"change": "要求回答必须附带一个英文国家名", "how": "在 `BasicQA` 里多加一行 `english_name: str = dspy.OutputField(desc='对应英文名')`。"},
                    {"change": "查看 DSPy 在背后自动帮你拼了什么提示词", "how": "在脚本末尾加上 `dspy.inspect_history(n=1)` 即可透明查看完整交互记录。"},
                ],
                "limits": "`Predict` 直接一步出答案、不做中间推导，适合简单事实问答和轻量抽取；遇到多步逻辑或数学题，建议换成 `dspy.ChainOfThought`。",
            },
            "module-pipeline": {
                "title": "自定义 dspy.Module 搭两段式客服管道：先判意图，再按意图草拟回复",
                "goal": "像 PyTorch 用 `nn.Module` 搭神经网络一样，DSPy 用 `dspy.Module` 搭复杂的大模型程序：在 `__init__` 里声明子模块（意图分类器 + 回复起草器），在 `forward` 里把第一步算出的意图喂给第二步。这样整个多步管道既能当一个整体调用，以后还能一键联合优化！",
                "result_summary": "一次调用自定义客服模块，依次产出识别出的 `intent` 意图类别以及贴合该意图的中文客服回复 `reply`。",
                "explain": [
                    {"target": "继承 dspy.Module（__init__ 装积木，forward 定流程）", "text": "在 `__init__` 里创建 `self.classify = dspy.Predict(ClassifyIntent)` 和 `self.draft = dspy.Predict(DraftReply)`，在 `forward(self, message)` 里串起调用逻辑。"},
                    {"target": "返回 dspy.Prediction(intent=..., reply=...)", "text": "把中间意图和最终回复打包进同一个 `Prediction` 返回，调用方既能拿最终回复，又能把意图存进统计看板。"},
                    {"target": "为什么要封成 Module 而不是写两个散装函数？", "text": "封成 `dspy.Module` 后，DSPy 优化器（如 `BootstrapFewShot`）能自动发现里面所有子预测器，一次性把两步的示范样例同时优化好。"},
                ],
                "modify": [
                    {"change": "在两步之间加入确定性 Python 业务判断", "how": "在 `forward` 里写普通 `if c.intent == 'refund':` 去查一下本地退款规则字符串，再把规则一并传给 `self.draft`。"},
                    {"change": "把第二步草拟回复换成思维链提升语气质量", "how": "在 `__init__` 里把 `self.draft` 改成 `dspy.ChainOfThought(DraftReply)` 即可。"},
                ],
                "limits": "串联两段预测意味着每次请求会发两次大模型调用，延迟和费用累加；且如果第一步意图分类判错了，第二步回复也会跟着走偏。",
            },
            "react-tool-agent": {
                "title": "用 dspy.ReAct 让模型“边思考边查库存工具”，查清件数后再回答",
                "goal": "想让 DSPy 程序也能像 Agent 一样主动调用外部 Python 函数查数据，只需把普通函数列表传给 `dspy.ReAct(Signature, tools=[lookup_stock])`。它会自动循环执行“思考要查啥 → 调库存工具 → 看返回件数 → 给出最终回答”。",
                "result_summary": "模型调用 `lookup_stock` 查出本地库存字典里的具体件数，并回答用户是否有货及剩余数量。",
                "explain": [
                    {"target": "dspy.ReAct(StockQA, tools=[lookup_stock])", "text": "ReAct 代表“推理（Reasoning）+ 行动（Acting）”。你只需要把带清晰类型注解和 docstring 的 Python 函数放进 `tools`，框架会自动管好整个多轮工具循环。"},
                    {"target": "工具查实时字典，模型负责组织自然回答", "text": "库存数字来自确定性的 `INVENTORY` 字典，杜绝大模型胡编库存；拿到结果后模型再整理成通顺中文回复。"},
                    {"target": "可以通过 trajectory 检查思考和调用轨迹", "text": "返回结果里附带了每一步的思考、工具名、入参和工具返回内容，排错非常直观。"},
                ],
                "modify": [
                    {"change": "控制工具最多循环几轮防止小模型死磕", "how": "初始化时传 `dspy.ReAct(..., max_iters=4)` 限制最大行动步数。"},
                    {"change": "再挂一个“查商品价格”工具让它同时回答库存和价格", "how": "写一个 `lookup_price(item_name: str) -> str` 函数并放进 `tools=[lookup_stock, lookup_price]`。"},
                ],
                "limits": "ReAct 依赖底座模型可靠地按格式发出工具调用；参数偏小的本地模型有时会出现多轮空转或传错商品名，可通过调低 `max_iters` 并在工具说明里列出示例商品名来缓解。",
            },
            "refine-constrained-output": {
                "title": "用 dspy.Refine + 评分函数自动重试，逼出“简短纯净”的达标答案",
                "goal": "让模型回答“东京是哪个国家的首都”时，它常常啰嗦写一整句“东京是日本的首都哦！”，而程序只需要干净的两个字“日本”。DSPy 3.x 用全新的 `dspy.Refine` 取代了旧版 `Assert/Suggest`：你写一个打分函数 `reward_fn`，不达标就自动带反馈重试，直到拿满分或达上限。",
                "result_summary": "通过 `Refine` 约束与自动重试，输出符合字数要求的简短国家名并打印对应的评分结果。",
                "explain": [
                    {"target": "def short_country_reward(args, pred) -> float", "text": "用纯 Python 代码客观检验模型输出（比如去掉句号后字数够短、不含多余废话就给 `1.0` 分，否则给 `0.0` 分）。"},
                    {"target": "dspy.Refine(module=..., N=3, reward_fn=..., threshold=1.0)", "text": "最多尝试 `N=3` 次；一旦某次得分达到 `threshold=1.0` 就立刻提前收工返回，否则把失败反馈喂给模型让它下一轮收敛改进。"},
                    {"target": "比单纯靠 Prompt 喊“千万别啰嗦”可靠得多", "text": "把格式底线从“口头恳求”升级成“代码硬检验 + 自动重考”，特别适合字数限制、JSON 格式或正则匹配约束。"},
                ],
                "modify": [
                    {"change": "改成“一次生成 3 个候选直接挑得分最高的（不看反馈重试）”", "how": "把 `dspy.Refine` 换成 `dspy.BestOfN(module=..., N=3, reward_fn=..., threshold=1.0)`。"},
                    {"change": "把校验规则换成检查输出必须匹配特定正则表达式（如日期 `YYYY-MM-DD`）", "how": "在 `reward_fn` 里用 `re.fullmatch(r'\\d{4}-\\d{2}-\\d{2}', pred.answer.strip())` 返回 `1.0` 或 `0.0`。"},
                ],
                "limits": "最坏情况下会发起 `N` 次大模型调用，耗时和费用按重试次数放大；如果 `reward_fn` 写得过于严苛，可能跑完 `N` 次仍拿不到满分，最终会返回得分最高的那一次候选。",
            },
            "retrieve-then-answer": {
                "title": "先检索本地文档片段再作答（零外部向量库跑通 DSPy 版 RAG）",
                "goal": "很多初学者以为做 RAG 必须先搭一整套复杂的向量数据库。其实 RAG 的核心架构只有两步：先用一个检索函数找出最相关的几条资料（`passages`），再把它们作为 `context` 字段连同 `question` 一起喂给 `dspy.ChainOfThought`。本案例用几行关键词检索零依赖跑通完整闭环。",
                "result_summary": "打印关键词检索召回的文档片段，以及模型基于这些片段生成的 Ollama 接入方法解答。",
                "explain": [
                    {"target": "把 context: list[str] 声明为 Signature 的输入字段", "text": "在 `Signature` 里同时放 `context`（检索到的资料列表）和 `question`（用户问题），模型就能清晰区分“参考资料”和“要回答的问题”。"},
                    {"target": "检索与生成彻底解耦", "text": "这里先用简单的关键词匹配检索 `DOCS` 跑通全流程；以后数据变大时，只要把检索函数换成 ChromaDB 或 Qdrant，后面的 DSPy 生成模块一行代码都不用改。"},
                    {"target": "用 ChainOfThought 提升据实作答准确度", "text": "先让模型在 `reasoning` 里对照 `context` 摘出关键依据，再写出最终 `answer`，更不容易脱离资料瞎编。"},
                ],
                "modify": [
                    {"change": "把本地关键词假检索替换成真实 ChromaDB 向量检索", "how": "在检索函数里调用 `collection.query(query_texts=[q], n_results=3)['documents'][0]` 返回真实语义召回片段。"},
                    {"change": "把“检索 + 生成”封装成一个完整的 `RAGModule(dspy.Module)`", "how": "新建 `dspy.Module` 子类，在 `forward(self, question)` 里先调检索再调 `self.generate(context=..., question=question)`，之后就能用 `BootstrapFewShot` 整体优化。"},
                ],
                "limits": "演示用的关键词检索不理解同义词，用户换一种说法提问可能召回无关片段；真实知识库规模超过几百条时建议换向量检索或混合检索。",
            },
        },
    },
    "agent-workflows/smolagents": {
        "taxonomy": [
            {
                "id": "agents",
                "name": "两种核心 Agent 入门（写代码 vs 调 JSON）",
                "description": "动手体验 Hugging Face `smolagents` 的两种范式：直接写 Python 代码干活的 `CodeAgent`，以及传统发 JSON 调工具的 `ToolCallingAgent`。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["code", "写代码执行（CodeAgent）"],
                    ["toolcalling", "JSON 调工具（ToolCallingAgent）"],
                ],
            },
            {
                "id": "tools",
                "name": "用 @tool 挂载自定义业务工具",
                "description": "把商品 SKU 查询函数包成标准工具，让 `CodeAgent` 在代码里像调普通函数一样直接调用。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["decorator", "装饰器定义业务工具"],
                ],
            },
            {
                "id": "models",
                "name": "对接本机 Ollama 模型的两条通路",
                "description": "同时验证 OpenAI 兼容客户端（`OpenAIModel`）和 `LiteLLMModel` 两条线路接入本机免费模型。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["openai-compat", "OpenAI 兼容与 LiteLLM 接入"],
                ],
            },
            {
                "id": "memory",
                "name": "多步任务链与执行过程回放观测",
                "description": "让 Agent 自主完成“查表 → 过滤 → 求和”多步协作，并学会流式监听、回放和导出每一步记忆日志。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["multistep", "多步查数过滤汇总"],
                    ["inspect", "流式监听与日志回放"],
                ],
            },
            {
                "id": "multi",
                "name": "经理与专职子 Agent 主从委派",
                "description": "用 `managed_agents` 让不带工具的经理 Agent 把专业查询活外包给持有知识库工具的子 Agent。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["managed", "主从委派（managed_agents）"],
                ],
            },
            {
                "id": "common",
                "name": "代码执行安全边界与导入白名单",
                "description": "亲眼验证 `CodeAgent` 内置解释器如何默认拦截危险模块导入，以及如何按需授权白名单。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["security", "模块导入白名单防护"],
                ],
            },
        ],
        "cases": {
            "custom-tool-decorator": {
                "title": "用 @tool 包装商品 SKU 查询函数，让 CodeAgent 像写普通代码一样调用它",
                "goal": "在 `smolagents` 里，给 `CodeAgent` 挂工具特别自然：用 `@tool` 装饰好一个商品查询函数后，Agent 在思考时就会直接写出 `info = sku_lookup(sku='SKU-2002')` 这行 Python 代码，拿到价格和库存后再判断能不能下单。",
                "result_summary": "Agent 调用 `sku_lookup` 查出 `SKU-2002`（机械键盘）的价格和库存，并给出是否可下单的明确结论。",
                "explain": [
                    {"target": "@tool 要求写齐 Google 风格 Args 说明与类型注解", "text": "`smolagents` 会强制校验工具函数的参数类型、返回值类型和 docstring 里的 `Args:` 说明——写不全会直接报错提醒，这样能倒逼你给模型提供最清晰的工具说明书。"},
                    {"target": "CodeAgent 直接在 Python 代码里调用工具", "text": "相比发 JSON 一次只能调一个工具，`CodeAgent` 可以在一段代码里循环调用 `sku_lookup`、做价格对比再算总价，步数更少、表达力更强。"},
                    {"target": "工具返回可读字符串或结构化信息", "text": "工具返回清晰的价格与库存文本后，Agent 就能直接基于真实目录数据做下单判断，不靠瞎猜。"},
                ],
                "modify": [
                    {"change": "让 Agent 一次对比两个 SKU 哪个更便宜", "how": "把提问改成“对比 SKU-1001 和 SKU-2002 的价格和库存，推荐有货且便宜的”，`CodeAgent` 会在同一段代码里连调两次工具对比。"},
                    {"change": "需要维护数据库连接等状态时改用 Tool 子类", "how": "继承 `from smolagents import Tool`，定义 `name`、`description`、`inputs`、`output_type` 和 `forward()` 方法。"},
                ],
                "limits": "工具文档字符串和参数示例写得越清楚，小模型调对的概率越高；本例使用的是内存假商品字典，上线需对接真实商品库或接口。",
            },
            "first-code-agent": {
                "title": "体验“代码即动作”：用最简 CodeAgent 自己写 Python 算出 1 到 20 的和",
                "goal": "为什么大模型老是算错数学题？因为它在用“猜下一个字”的方式硬算！Hugging Face 的 `CodeAgent` 换了个聪明思路：不让模型自己心算，而是让它写一小段 Python 代码（比如 `sum(range(1, 21))`）在安全解释器里跑完再报答案。本案例不挂任何外部工具，带你零门槛体验这种范式。",
                "result_summary": "Agent 自动生成并执行求和 Python 代码，准确打印最终答案 `210`。",
                "explain": [
                    {"target": "CodeAgent(tools=[], model=model, max_steps=6)", "text": "就算 `tools=[]` 一个外部工具都不给，`CodeAgent` 天生就会写 Python 代码来算术、处理字符串和做逻辑推理；`max_steps=6` 防止出错时无限重试。"},
                    {"target": "“代码即动作”为什么更稳、更省步数", "text": "遇到复杂计算或循环筛选时，写 3 行 Python 一步算准，比用 JSON 工具来回调用十几次省 Token 得多，也彻底杜绝算术幻觉。"},
                    {"target": "verbosity_level=1 查看思考与执行日志", "text": "在终端可以直观看到模型每一轮写了什么代码、解释器跑出了什么结果，非常适合教学和排错。"},
                ],
                "modify": [
                    {"change": "给它出一道更难的数学题（比如求 100 以内所有质数之和）", "how": "直接改 `agent.run('计算 100 以内所有质数的和')`，体验它自己写循环筛质数秒出准确结果。"},
                    {"change": "静默运行只输出最终结果", "how": "把 `verbosity_level=1` 改成 `verbosity_level=0`。"},
                ],
                "limits": "需要底座模型具备基本的写 Python 代码能力；如果题目太复杂导致多次写错代码，超过 `max_steps` 后会提前中止。",
            },
            "managed-agents": {
                "title": "主从多 Agent 委派（managed_agents）：经理自己没工具，把售后问题派给 FAQ 专员",
                "goal": "把所有部门的工具全塞给同一个大管家容易混乱。在 `smolagents` 里，你可以建一个持有 `faq_lookup` 工具的“售后专员 Agent”，再把它放进“经理 Agent”的 `managed_agents=[faq_specialist]` 里——经理自己零工具，遇到售后问题直接像调函数一样把任务委派给专员。",
                "result_summary": "经理 Agent 把退款咨询委派给 `faq_specialist`，专员查完 FAQ 工具回报后，经理整理输出中文退款规则说明。",
                "explain": [
                    {"target": "子 Agent 必须写清 name 和 description", "text": "经理是靠子 Agent 的 `name`（如 `faq_specialist`）和 `description` 来知道“手下有谁、各自擅长干嘛”的，这两个字段写得越具体，委派越准。"},
                    {"target": "CodeAgent(tools=[], managed_agents=[faq_specialist])", "text": "对经理来说，调用子 Agent 就像调用一个高级 Python 函数（例如 `faq_specialist(task='查询退款政策')`），职责边界非常干净。"},
                    {"target": "隔离复杂工具，防止主脑上下文爆炸", "text": "每个专职子 Agent 只看自己领域的那几个工具和中间步骤，最后只把精炼结论汇报给经理。"},
                ],
                "modify": [
                    {"change": "再给经理配第二位“物流专员”子 Agent", "how": "新建带物流查询工具的 `shipping_specialist`，并放进 `managed_agents=[faq_specialist, shipping_specialist]`。"},
                    {"change": "把经理换成更强的模型、专员保留本机轻量模型", "how": "分别为 `manager` 和 `faq_specialist` 传入不同的 `model` 实例。"},
                ],
                "limits": "本地参数量较小的模型担任经理时，偶尔会出现不委派、自己胡乱回答的情况；排查时可把 `verbosity_level` 调高，确认日志中确实出现了对 `faq_specialist` 的调用。",
            },
            "multi-step-research": {
                "title": "多步自主分析：让 CodeAgent 自己连跑“拉订单 → 筛上海 → 算总金额”",
                "goal": "真实办公数据往往不能一步到位：需要先查出全量订单，再筛选出上海地区的记录，最后把金额加总。本案例给 `CodeAgent` 挂上查询和汇总工具，看它如何在多轮思考与代码执行中自己拆步骤、记住中间结果并算出精准总和。",
                "result_summary": "Agent 依次查出订单列表、筛出上海的 `A1/A3/A5` 三笔订单并算出总金额 `225`。",
                "explain": [
                    {"target": "多步 ReAct 记忆自动衔接上下文", "text": "第一步拿到订单列表后，`CodeAgent` 会把变量保留在当前执行环境与记忆里，第二步直接拿上一步的变量做筛选和汇总，不用人工干预。"},
                    {"target": "代码过滤比让模型肉眼数数准 100 倍", "text": "在 Python 里写 `[o for o in orders if o['city'] == 'Shanghai']` 绝不会漏行或算错加法，非常适合表格和报表分析任务。"},
                    {"target": "合理设置 max_steps 留足推理余量", "text": "多步任务通常需要 3–6 轮思考与纠错，`max_steps` 设太小（比如 2）容易还没汇总完就被强制掐断。"},
                ],
                "modify": [
                    {"change": "让它改为按城市分组统计所有城市的订单总额", "how": "把提问改成“统计每个城市的订单数量和总金额，按金额从高到低输出”。"},
                    {"change": "开启规划步（planning_interval）先列计划再干活", "how": "在 `CodeAgent(..., planning_interval=3)` 里设置规划间隔，复杂长任务更不容易跑偏。"},
                ],
                "limits": "本地小模型偶尔会偷懒跳过工具或漏掉某一条过滤条件；涉及关键财务统计时建议在最终输出里同时要求列出明细 ID 以便核对。",
            },
            "openai-compat-ollama": {
                "title": "两种方式把 smolagents 接到本机 Ollama：OpenAIModel 与 LiteLLMModel 对比",
                "goal": "`smolagents` 不绑定 Hugging Face 云端推理服务，本地跑免费 Ollama 有两条最稳的路：一是轻量直接的 `OpenAIModel`（即 `OpenAIServerModel`）走 `/v1` 兼容口，二是可以通吃上百家厂商的 `LiteLLMModel`。本案例两条路各跑一道算术题，直观验证都畅通。",
                "result_summary": "打印环境配置并确认 `OpenAIServerModel is OpenAIModel`，随后两条通路各自驱动 `CodeAgent` 算出正确数字答案。",
                "explain": [
                    {"target": "路径 A：OpenAIModel（轻量直连 /v1）", "text": "直接用官方 `openai` 客户端连接 `http://127.0.0.1:11434/v1`，启动快、依赖轻，只连 Ollama 或 OpenAI 兼容服务时首选它。"},
                    {"target": "路径 B：LiteLLMModel（跨百款厂商统一路由）", "text": "如果项目里要频繁在 Ollama、Claude、Gemini、DeepSeek 之间切换，用 `LiteLLMModel` 只需改模型前缀字符串就能无缝迁移。"},
                    {"target": "OpenAIServerModel is OpenAIModel（新旧类名等价）", "text": "网上老教程常见 `OpenAIServerModel`，新版已简化为 `OpenAIModel`，两者其实指向同一个类，不用纠结。"},
                ],
                "modify": [
                    {"change": "改连云端 OpenAI 或 DeepSeek API", "how": "把 `api_base` 换成云端地址并传入真实 `api_key`（建议从环境变量 `os.environ['...']` 读取，不要明文写进代码）。"},
                    {"change": "调整模型最大生成长度防止长代码被截断", "how": "在初始化模型时传入 `max_tokens=2048`。"},
                ],
                "limits": "`LiteLLMModel` 首次导入时因为要加载大量厂商配置表会比 `OpenAIModel` 慢一两秒；运行前务必确认本机 Ollama 已启动且目标模型已下载。",
            },
            "restricted-imports-codeagent": {
                "title": "亲眼看懂 CodeAgent 的安全护栏：默认拦截未授权 import，加白名单才放行",
                "goal": "很多开发者一听“让 AI 自己写 Python 代码并执行”第一反应就是“那它把我家文件删了怎么办？”。`smolagents` 内置了受限的 `LocalPythonExecutor`：默认只放行 `math`、`re` 等极少数安全基础库，哪怕 `import json` 或 `import os` 都会被当场拦截，只有你显式加入白名单才放行。",
                "result_summary": "三段测试清晰展示：`import math` 默认通过、`import json` 被 `InterpreterError` 拦截、加入白名单授权后 `import json` 顺利通过。",
                "explain": [
                    {"target": "默认极小安全白名单（BASE_BUILTIN_MODULES）", "text": "`LocalPythonExecutor` 解析代码的抽象语法树（AST）逐行解释执行，不在默认白名单里的模块（如 `os`、`subprocess`、`shutil`）一律禁止导入，挡住常见误删和命令执行风险。"},
                    {"target": "additional_authorized_imports=['json'] 按需放权", "text": "当你的业务确实需要 Agent 用 `pandas`、`numpy` 或 `json` 处理数据时，只把需要的库名加进白名单，做到“最小权限原则”。"},
                    {"target": "为什么还要区分本地受限解释器与容器沙箱", "text": "本机 AST 解释器足以防住普通模型乱写代码，但如果面向外部不可信用户开放，仍应把代码执行隔离到 Docker / E2B / Modal 等独立沙箱里。"},
                ],
                "modify": [
                    {"change": "在真实 `CodeAgent` 里允许它使用 `json` 和 `datetime`", "how": "初始化时传 `CodeAgent(tools=[], model=model, additional_authorized_imports=['json', 'datetime'])`。"},
                    {"change": "测试拦截危险的 `import os` 会报什么错", "how": "把测试代码里的 `import json` 换成 `import os; os.listdir('.')`，确认同样被 `InterpreterError` 拦下。"},
                ],
                "limits": "`LocalPythonExecutor` 属于进程内 AST 受限解释器，不是操作系统级强隔离沙箱；处理不可信公网用户输入时，切勿授权 `os`/`subprocess`/`pathlib`，并优先改用容器沙箱执行器（`executor_type='docker'` 或 `'e2b'`）。",
            },
            "stream-agent-logs": {
                "title": "实时流式观察 Agent 每一步做了什么（stream=True），并事后回放完整记忆",
                "goal": "多步 Agent 一旦跑了 5 秒没出结果，开发者最想知道“它现在卡在第几步？写了啥代码？工具返回了啥？”。本案例演示用 `agent.run(..., stream=True)` 边跑边拿每一步事件，跑完后还能用 `replay()` 和 `write_memory_to_messages()` 回放完整轨迹。",
                "result_summary": "逐条打印流式产出的 `MemoryStep` 类型与最终结果，并展示回放日志和导出的标准消息视图片段。",
                "explain": [
                    {"target": "agent.run(task, stream=True) 实时吐出每步事件", "text": "开启 `stream=True` 后返回值变成生成器，每走完一个思考/执行步就会立刻 `yield` 一个步骤对象，非常适合给 Web 前端推实时进度条。"},
                    {"target": "agent.replay() 事后一键重放排错", "text": "任务跑完后调 `replay()` 可以把当时每一步的思考、代码和报错原汁原味重新打印一遍，复盘极方便。"},
                    {"target": "agent.write_memory_to_messages() 导出标准对话记录", "text": "把内部步骤记忆转成标准的 role/content 消息列表，方便存进数据库审计日志或做后续评测分析。"},
                ],
                "modify": [
                    {"change": "只把执行出错的步骤单独高亮记录下来", "how": "在 `for step in agent.run(..., stream=True):` 循环里检查 `getattr(step, 'error', None)`，非空时写入告警日志。"},
                    {"change": "连续追问第二个问题时保留上一轮记忆", "how": "第二次调用时传 `agent.run('再把刚才的结果加 10', reset=False)`，不清空历史记忆接着算。"},
                ],
                "limits": "开启 `stream=True` 时必须用 `for` 循环把生成器消费完，Agent 才会真正一步步跑完；若只调了 `agent.run(..., stream=True)` 而不迭代，任务根本不会启动。",
            },
            "toolcalling-agent-weather": {
                "title": "用传统 JSON 工具调用范式（ToolCallingAgent）查本地城市天气并中文总结",
                "goal": "如果你的底座模型擅长标准 JSON Function Calling，或者团队出于安全合规策略不想让模型生成任何可执行 Python 代码，就可以改用 `ToolCallingAgent`——它只输出结构化 JSON 来调用你注册好的工具，绝不执行自由代码。",
                "result_summary": "Agent 通过标准 JSON 工具调用触发 `get_weather` 查出上海多云 22°C，并整理成中文天气摘要。",
                "explain": [
                    {"target": "ToolCallingAgent vs CodeAgent 核心区别", "text": "`CodeAgent` 通过写 Python 代码组合工具（强在循环、算术和数据处理）；`ToolCallingAgent` 通过输出标准 JSON 一次调一个工具（强在安全可控、零代码执行风险）。"},
                    {"target": "同一套 @tool 工具两边无缝通用", "text": "写好的 `@tool def get_weather(city: str) -> str:` 既可以传给 `CodeAgent`，也可以原封不动传给 `ToolCallingAgent`，随时按需切换范式。"},
                    {"target": "确定性本地字典保障离线可复现", "text": "开发和测试阶段先用内置 `_WEATHER` 字典跑通完整调用链，确认模型能准确传出 `city='shanghai'` 后再换真实天气 API。"},
                ],
                "modify": [
                    {"change": "让工具兼容中文城市名（如用户问“上海”而不是“Shanghai”）", "how": "在 `_WEATHER` 里同时支持中文键或在函数内把常见中文城市名映射成拼音键后再查表。"},
                    {"change": "把 `ToolCallingAgent` 一行换成 `CodeAgent` 对比两种运行日志", "how": "只改类名、工具和提问完全不变，运行后对比两者的步骤数与日志形态。"},
                ],
                "limits": "`ToolCallingAgent` 高度依赖底座模型的原生 JSON 工具调用能力；部分小模型容易拼错参数名或漏传必填字段。演示天气为固定假数据，不反映真实气象。",
            },
        },
    },
    "rag-vector/chromadb": {
        "taxonomy": [
            {
                "id": "client-collection",
                "name": "本地持久化建库与集合管理",
                "description": "免装独立数据库服务，在本地文件夹建一个能重启保留的 ChromaDB 向量库，并创建、获取或删除集合（相当于数据表）。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["persist", "本地落盘初始化"],
                    ["crud", "创建、获取与删除集合"],
                ],
            },
            {
                "id": "add-query",
                "name": "往库里存文档并按相似度搜索",
                "description": "把文本、唯一编号和标签写入集合，再传入一句查询词找出语义最相近的 Top-K 文档。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["add", "写入文档与标签"],
                    ["query", "相似度语义检索"],
                ],
            },
            {
                "id": "metadata",
                "name": "按标签过滤、按 ID 精查与更新内容",
                "description": "搜索时叠加 `where` 条件只查特定语言或分类、按 ID 直接取原文，以及原地修改已有文档和标签。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["filter", "按元数据条件过滤（where）"],
                    ["get", "按 ID 直接读取原文"],
                    ["update", "原地更新文档与标签"],
                ],
            },
        ],
        "cases": {
            "add-documents": {
                "title": "往 ChromaDB 集合里批量写入文档、唯一 ID 和元数据标签",
                "goal": "往向量数据库灌数据（做 RAG 知识库建索引）时，每条文档通常带三样东西：正文文本（`documents`）、不重复的唯一编号（`ids`）以及方便后续筛选的附加标签（`metadatas`，如来源文件、语言、分类）。本案例演示最标准的 `collection.add(...)` 批量写入写法。",
                "result_summary": "成功向 `docs` 集合写入多条带标签的文档，集合计数准确增加且全程离线秒跑通。",
                "explain": [
                    {"target": "documents / metadatas / ids 三个列表按位置一一对应", "text": "第 0 条正文对应第 0 个标签字典和第 0 个 ID；`ids` 是必填的字符串列表且同一集合内绝不能重复，通常用 `doc-1` 或文件哈希值。"},
                    {"target": "embedding_function 自动把文本变向量", "text": "写入时不需要自己提前算好浮点向量——只要创建集合时绑定了 `embedding_function`，`add()` 会自动帮你算向量并一并入库。"},
                    {"target": "关闭匿名遥测（ANONYMIZED_TELEMETRY=False）", "text": "本地离线开发或内网环境里顺手关掉遥测上报，启动更快也不发多余外网请求。"},
                ],
                "modify": [
                    {"change": "避免重复跑脚本时因 ID 已存在而报错", "how": "把 `col.add(...)` 换成 `col.upsert(...)`（存在就覆盖更新、不存在就新增），重复跑脚本天然幂等。"},
                    {"change": "切换成真实中文语义嵌入模型（如 Sentence-Transformers 或 Ollama）", "how": "把演示用的 `HashEmbeddingFunction()` 替换成 `OllamaEmbeddingFunction` 或 `SentenceTransformerEmbeddingFunction`。"},
                ],
                "limits": "本案例为免下载几百 MB 权重模型，使用了确定性 `HashEmbeddingFunction` 演示 API 流程，不具备真实语义理解能力；真实 RAG 项目务必换用专业嵌入模型。另外 `metadatas` 的值只支持 `str/int/float/bool`，不能直接嵌套字典或列表。",
            },
            "create-get-collection": {
                "title": "在本地向量库里新建集合（类似建表），再按名字重新取回来",
                "goal": "ChromaDB 里的 **Collection（集合）** 就相当于传统关系数据库里的一张“表”（比如一张存产品手册、一张存客服 FAQ）。本案例演示如何新建集合、按名称取回集合，以及最省心的“有就拿、没有就建”写法。",
                "result_summary": "在本地持久化目录中成功创建命名集合并按名称取回，验证集合对象可用。",
                "explain": [
                    {"target": "create_collection vs get_collection", "text": "`create_collection('name')` 建新集合（同名已存在会直接报错）；`get_collection('name')` 取已有集合（不存在会报错），适合明确区分初始化与读取阶段。"},
                    {"target": "日常最推荐：get_or_create_collection('name')", "text": "脚本每次重启都会跑一遍时，用 `get_or_create_collection` 可以做到“第一次自动建，以后直接打开接着用”，最不易报错。"},
                    {"target": "读取集合时要传入同一个 embedding_function", "text": "写入和检索必须用同一套向量算法，否则同一句话算出来的向量空间完全对不上，搜出来的全是乱码结果。"},
                ],
                "modify": [
                    {"change": "把相似度距离算法从默认 L2 欧氏距离改成余弦相似度（cosine）", "how": "建集合时传入 `metadata={'hnsw:space': 'cosine'}`，多数文本嵌入模型在余弦距离下效果更直观。"},
                    {"change": "查看当前数据库里一共建了哪些集合", "how": "调用 `client.list_collections()` 即可列出全部集合。"},
                ],
                "limits": "集合名称有命名规范（长度 3–63 字符、只允许字母数字下划线和短横线、首尾不能是符号）；本例用确定性哈希嵌入仅演示集合 API。",
            },
            "delete-collection": {
                "title": "彻底删除不再需要的集合并确认清理干净（重建索引前常用）",
                "goal": "当你换了一个新的嵌入模型、或者调整了文档切块大小需要推倒重来时，最干净的做法就是直接删掉旧集合重新建，避免新旧两套向量混在一起污染搜索结果。本案例演示 `client.delete_collection('temp')` 并验证它已彻底消失。",
                "result_summary": "先创建 `temp` 集合再将其删除，确认列表中不再包含该集合。",
                "explain": [
                    {"target": "client.delete_collection('temp')", "text": "按集合名字一次性删除整个集合以及里面存放的所有文档、向量和元数据，不可撤销。"},
                    {"target": "删除后再检查确认（防止残留旧索引）", "text": "调用 `list_collections()` 或尝试 `get_collection` 捕获异常，确保旧集合确实已清掉后再重建新索引。"},
                    {"target": "只删几条文档 vs 删整个集合", "text": "只想删某几篇过期文档时用 `col.delete(ids=['id1'])` 或 `col.delete(where={'source': 'old.md'})`；整库换嵌入模型重建才用 `delete_collection`。"},
                ],
                "modify": [
                    {"change": "只删除集合里 `source='draft.md'` 的几条旧文档而不是删整张表", "how": "调用 `col.delete(where={'source': 'draft.md'})`。"},
                    {"change": "删除一个可能本来就不存在的集合时不让脚本崩溃", "how": "先检查名称是否在 `[c.name for c in client.list_collections()]` 里，存在才调用 `delete_collection`。"},
                ],
                "limits": "`delete_collection` 会永久删除数据且没有回收站；如果删除不存在的集合名会抛出 `ValueError` / `NotFoundError`，脚本化清理时记得先做存在性判断。",
            },
            "get-by-ids": {
                "title": "不用做向量搜索，直接按文档 ID 精确把原文和标签取出来（collection.get）",
                "goal": "有时候你已经明确知道某篇文档的编号（比如用户点了引用角标 `[doc-2]`，或者你想检查某条记录有没有入库成功），这时候不需要算向量相似度，直接用 `collection.get(ids=[...])` 就能像查主键一样秒速精准取出原文和元数据。",
                "result_summary": "按指定 ID 精确读取回对应的文档正文和 `metadata` 标签，无需触发任何向量检索。",
                "explain": [
                    {"target": "collection.get(ids=['...']) 精确主键查询", "text": "直接按唯一 ID 拉取记录，不经过近似向量搜索，100% 确定且速度极快。"},
                    {"target": "与 collection.query() 的返回结构差异", "text": "`query()` 因为支持一次查多个问题，返回的是嵌套两层列表（`res['documents'][0]`）；而 `get()` 直接返回扁平一层列表（`res['documents']`），别混用下标！"},
                    {"target": "用 include=[...] 按需只取想要的字段", "text": "默认返回 `documents` 和 `metadatas`；如果调试时想把底层向量数组也一起拉出来看，传 `include=['documents', 'metadatas', 'embeddings']` 即可。"},
                ],
                "modify": [
                    {"change": "不按 ID，而是直接列出集合里所有 `lang='zh'` 的中文文档", "how": "调用 `col.get(where={'lang': 'zh'})` 就能把满足标签条件的全部记录拉出来。"},
                    {"change": "数据多时分页预览前 10 条文档", "how": "调用 `col.get(limit=10, offset=0)` 实现分页浏览。"},
                ],
                "limits": "如果传入的 `ids` 里包含不存在的编号，`get()` 不会报错，而是静默忽略它只返回存在的那部分；核对入库完整性时记得对比返回列表长度。",
            },
            "metadata-where-filter": {
                "title": "做向量搜索时顺带按标签过滤（where 参数）：例如只搜中文文档",
                "goal": "真实知识库里往往混着中英文文档、不同部门资料或者新旧版本手册。如果直接全库搜向量，很容易把英文版或去年的作废政策搜出来。在 `collection.query(..., where={'lang': 'zh'})` 里加上元数据过滤条件，就能先圈定范围再做语义排序！",
                "result_summary": "在混合语料库里带上 `where` 语言条件检索，返回结果严格只包含指定语言的文档。",
                "explain": [
                    {"target": "where={'lang': 'zh'}（精准属性过滤）", "text": "要求返回结果的 `metadata['lang']` 必须严格等于 `'zh'`，先把无关语种/部门/租户的数据一刀切掉，再从剩下的文档里按向量相似度挑最相关的。"},
                    {"target": "多租户隔离与权限控制的基石", "text": "给每个用户或项目的文档打上 `tenant_id` 标签，查询时强制带上 `where={'tenant_id': current_user_tenant}`，就能防止不同客户之间互相搜到对方机密文档。"},
                    {"target": "支持丰富的比较与组合运算符", "text": "除了等值匹配，还支持 `$ne`（不等于）、`$gt` / `$lt`（大于/小于年份或版本号）、`$in`（在列表中）以及 `$and` / `$or` 组合条件。"},
                ],
                "modify": [
                    {"change": "同时满足两个条件（例如中文 且 年份 ≥ 2025）", "how": "写成 `where={'$and': [{'lang': 'zh'}, {'year': {'$gte': 2025}}]}`。"},
                    {"change": "额外再要求文档正文必须包含某个精确关键词", "how": "叠加 `where_document={'$contains': '退货'}` 参数，实现元数据 + 正文字面双重过滤。"},
                ],
                "limits": "过滤条件写得太窄时，库里符合条件的文档数可能少于你请求的 `n_results`，ChromaDB 会只返回实际够数的那几条（甚至空列表）；本例用哈希嵌入演示过滤机制，真实检索需换真实语义嵌入模型。",
            },
            "persistent-client-path": {
                "title": "用 PersistentClient 在本地文件夹建一个重启不丢数据的向量库",
                "goal": "ChromaDB 默认的 `Client()`（内存模式）进程一关数据全没，每次启动都要重新算向量很浪费时间。换成 `chromadb.PersistentClient(path='你的目录')`，它会自动在本地目录生成 SQLite + 向量索引文件，下次运行脚本直接秒开复用。",
                "result_summary": "在指定本地目录成功初始化 `PersistentClient` 并创建/获取 `boot` 集合，验证文件已落盘。",
                "explain": [
                    {"target": "chromadb.PersistentClient(path=str(PATH))", "text": "只需指定一个本地文件夹路径，不需要安装 Docker、也不用单独启动任何数据库后台进程，就像 SQLite 一样开箱即用。"},
                    {"target": "get_or_create_collection('boot', ...)", "text": "配合持久化客户端使用时，首次运行会建库落盘，第二次运行同一份脚本会直接加载硬盘上已有的数据和向量索引。"},
                    {"target": "重启验证持久化是否生效", "text": "重新实例化指向同一路径的 `PersistentClient`，之前写入的集合和文档条数依然完好无损。"},
                ],
                "modify": [
                    {"change": "把数据存到你项目目录里长期保留（而不是 `/tmp` 临时目录）", "how": "把 `PATH = Path('/tmp/...')` 改成 `Path('./data/chroma_db')`（并把该目录加进 `.gitignore` 避免提交二进制索引到 Git）。"},
                    {"change": "跑单元测试时想要纯内存零磁盘残留", "how": "把 `PersistentClient(path=...)` 换成 `chromadb.EphemeralClient()`。"},
                ],
                "limits": "`PersistentClient` 适合单进程本地工具、原型和中小规模（几万到几十万条）知识库；如果有多台 Web 服务器需要同时并发写入同一个向量库，应改用独立部署的 Chroma `HttpClient` 服务模式。",
            },
            "query-similarity": {
                "title": "用 collection.query(query_texts=...) 按相似度召回最相关的 Top-K 文档",
                "goal": "把文档存进向量库后，最核心的动作就是“拿用户的问题去搜出最像的几段原文”。本案例演示 `collection.query` 的完整入参（`query_texts`、`n_results`）以及如何正确解包它返回的二维结果字典。",
                "result_summary": "传入查询文本后按相似度排序召回 Top-K 文档、对应 ID、标签与距离分数。",
                "explain": [
                    {"target": "query_texts=['你的问题'] 与 n_results=2", "text": "`query_texts` 接收一个列表（支持一次批量搜多个问题），`n_results` 控制每个问题最多返回最相近的几条文档。"},
                    {"target": "看懂二维返回结构：res['documents'][0]", "text": "因为允许一次传多个问题，所以返回的 `ids`、`documents`、`metadatas`、`distances` 全都是两层嵌套列表；查单个问题时，记得先取 `[0]` 才是第 1 个问题的命中清单！"},
                    {"target": "distances 越小代表越相似", "text": "ChromaDB 返回的是“距离”而不是“相似度百分比”，默认情况下距离值越接近 0，说明这条文档和你的问题越匹配。"},
                ],
                "modify": [
                    {"change": "优雅地把命中的文档、标签和距离配对遍历打印", "how": "用 `for doc, meta, dist in zip(res['documents'][0], res['metadatas'][0], res['distances'][0]): print(dist, meta, doc)`。"},
                    {"change": "一次批量查询两个不同问题", "how": "传 `query_texts=['退货政策', '运费标准']`，然后分别从 `[0]` 和 `[1]` 取出各自结果。"},
                ],
                "limits": "如果请求的 `n_results` 大于集合里实际总文档数，ChromaDB 会给出提示并自动截断为实际总数；本例用确定性 `HashEmbeddingFunction` 仅验证接口调用，真实语义召回需换真实嵌入模型。",
            },
            "update-documents": {
                "title": "文档内容或标签改了怎么办？用 collection.update 原地更新并自动重算向量",
                "goal": "公司的售后政策从“7 天退货”改成了“15 天退货”，或者某篇文档换了版本号——不需要删库重建，只需拿着原来的文档 ID 调用 `collection.update(...)`，ChromaDB 会原地更新正文和元数据，并自动用新正文重新算一遍向量覆盖旧向量。",
                "result_summary": "按已有 ID 成功更新文档正文和 `metadata`，随后用 `get()` 读回确认内容与标签已同步变为最新版本。",
                "explain": [
                    {"target": "col.update(ids=[...], documents=[...], metadatas=[...])", "text": "按 `ids` 精准定位已有记录：如果传了新的 `documents`，底层会自动重新调用 `embedding_function` 生成新向量；如果只想改标签不改正文，也可以只传 `metadatas`。"},
                    {"target": "update vs upsert 的核心区别", "text": "`update()` 只改**已经存在**的 ID（如果 ID 不存在会被忽略或警告）；如果不确定这条文档以前入过库没有，直接用 `upsert()` 更省心，不存在自动新增、存在自动更新。"},
                    {"target": "增量维护知识库避免全量重跑", "text": "搭配文件修改时间或内容哈希检查，每天只把改过的几篇文档 `upsert` 进库，几万篇文档的知识库也能秒级同步更新。"},
                ],
                "modify": [
                    {"change": "只更新某条文档的版本标签而不动正文（省去重算向量）", "how": "只传 `col.update(ids=['doc-1'], metadatas=[{'version': 2}])` 即可。"},
                    {"change": "把新增和更新合成同一套同步代码", "how": "把 `col.update(...)` 替换成 `col.upsert(...)`。"},
                ],
                "limits": "更新 `metadatas` 时是整条字典替换（而不是局部合并单个键），如果原记录有 `{'lang': 'zh', 'v': 1}` 而更新时只传 `{'v': 2}`，原来的 `'lang'` 键会被丢掉，记得把保留的旧字段一起带上。",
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

#!/usr/bin/env python3
"""Wave 2A content upgrade: langgraph, mcp, pydantic-ai, litellm (37 cases)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "agent-workflows/langgraph": {
        "taxonomy": [
            {
                "id": "graphs",
                "name": "搭建最简流程图（StateGraph 入门）",
                "description": "用一张共享“状态表”把几个处理步骤按固定顺序串起来，一口气跑完拿到最终结果。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["basics", "顺序步骤流水线"],
                ],
            },
            {
                "id": "routing",
                "name": "按条件分岔、循环与跳转",
                "description": "在运行过程中根据当前结果动态决定下一步走哪条分支、打回重写，或直接跳到指定步骤。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["conditional", "条件分支与打回循环"],
                    ["command", "一步更新并跳转（Command）"],
                ],
            },
            {
                "id": "parallel",
                "name": "多路同时并行再汇总结果",
                "description": "把互不依赖的步骤拆出去同时跑（固定多分支，或按列表长度动态派发），最后自动汇总成一条结论。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["fanout", "固定多路并行汇总"],
                    ["mapreduce", "按列表动态分发并选优"],
                ],
            },
            {
                "id": "persistence",
                "name": "跨多轮对话记住上下文（存档点）",
                "description": "给每次会话分配一个房间号（thread_id）并挂上存档器，多次调用之间自动记住历史记录。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["memory", "同一会话多轮记忆"],
                ],
            },
            {
                "id": "hitl",
                "name": "运行到一半暂停等人工审批（HITL）",
                "description": "遇到退款、发邮件等高风险动作时先自动暂停，把待审信息亮出来，等人类批准后再接着往下跑。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["approve", "暂停审批再继续执行"],
                ],
            },
            {
                "id": "tools",
                "name": "让节点自动调用外部工具并循环",
                "description": "把 Python 函数注册成工具交给 `ToolNode` 执行，跑通“做决策 → 调工具 → 看结果再答复”的闭环。",
                "color": "lime",
                "kind": "outcome",
                "groups": [
                    ["toolnode", "工具调用闭环（ToolNode）"],
                ],
            },
            {
                "id": "common",
                "name": "通用可观测与流式进度",
                "description": "不干等整个流程跑完，每完成一个步骤就立刻实时吐出这一步改了什么。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["streaming", "逐步流式查看每步产出"],
                ],
            },
        ],
        "cases": {
            "basic-linear-graph": {
                "title": "从零搭一条 3 步订单处理流水线（检验 → 补全 → 汇总）",
                "goal": "刚接触 LangGraph 最容易被“状态图（StateGraph）”这个词吓住。其实它就像一张公用的“订单流转单”：每个步骤（节点）从单子上读自己需要的字段，只写回自己新增的字段，最后一次调用 `invoke` 就能走完全程。本案例不依赖大模型，用 3 步订单流水线带你跑通第一个图。",
                "result_summary": "合法订单输出 `OK|#订单号|等级` 格式摘要，非法订单输出 `FAIL` 提示。",
                "explain": [
                    {"target": "OrderState(TypedDict) 共享流转单", "text": "先定义整条流程里会用到的所有字段（订单号、等级、是否合法、摘要）；后面每个节点函数收到的 `state` 就是这张单子的当前版本。"},
                    {"target": "节点函数只返回“改动的字段”", "text": "比如 `validate` 只返回 `{'valid': ok}`，不用把没改动的字段原样抄一遍，LangGraph 会自动把返回值合并进总状态里。"},
                    {"target": "START → validate → enrich → summarize → END", "text": "用 `add_edge` 把起点、三个步骤和终点依次连成一条线，再 `compile()` 编译成可执行应用，最后一次 `invoke(...)` 跑完全程。"},
                ],
                "modify": [
                    {"change": "在 `enrich` 和 `summarize` 之间再插一步“计算折扣”", "how": "在 `OrderState` 里加个 `discount: float` 字段，写个新节点函数并用 `add_node` + `add_edge` 接进流水线。"},
                    {"change": "把整个订单处理流程导成流程图图片看一眼", "how": "对编译后的图调用 `app.get_graph().draw_mermaid()`，就能打印出可直接渲染的 Mermaid 流程图代码。"},
                ],
                "limits": "本案例是纯规则的直线流程，不包含大模型、分支判断或历史存档；真正复杂的工作流会在此基础上叠加条件边和存档器。",
            },
            "checkpoint-thread-memory": {
                "title": "给工作流挂上“记忆存档器”，同一会话多次调用自动记住历史笔记",
                "goal": "普通工作流跑完一次就把状态丢了，第二次调用完全不记得刚才聊过什么。只要在编译图时挂上存档器（Checkpointer），并在每次调用时传入同一个会话编号（`thread_id`），图就会像游戏存档一样自动续接上次的记忆。",
                "result_summary": "第一次调用记住一条事实，第二次在同一会话里提问“回忆”时，成功读回之前累加的笔记列表。",
                "explain": [
                    {"target": "InMemorySaver() 存档器", "text": "在 `compile(checkpointer=InMemorySaver())` 里挂上内存存档器，每跑完一步它都会把当前状态自动拍一张快照存下来。"},
                    {"target": "config={'configurable': {'thread_id': ...}}", "text": "`thread_id` 就像聊天窗口的房间号：两次 `invoke` 传同一个 `thread_id`，就会接着上一轮的状态往下走；换一个 `thread_id` 则是全新独立会话。"},
                    {"target": "Annotated[list[str], operator.add] 追加而非覆盖", "text": "普通字段第二次返回会直接覆盖旧值；加上 `operator.add` 这个合并规则（reducer）后，新笔记会自动拼接到旧笔记列表后面，不会把历史覆盖掉。"},
                ],
                "modify": [
                    {"change": "同时模拟两个互不干扰的用户会话", "how": "用 `thread_id='user-a'` 和 `thread_id='user-b'` 分别调用，会发现两边的笔记完全隔离。"},
                    {"change": "重启程序后依然保留记忆（不丢数据）", "how": "把 `InMemorySaver` 换成持久化的 `SqliteSaver` 或 `PostgresSaver`，把存档写进真实数据库。"},
                ],
                "limits": "`InMemorySaver` 只存在当前进程内存里，脚本退出或服务重启后所有记忆都会清空，仅适合本地开发、演示与单元测试。",
            },
            "command-goto-update": {
                "title": "在节点内部用 Command 一步完成“更新数据 + 决定跳去哪一步”",
                "goal": "传统做法是节点函数只负责算数据，还要在外面再写一个路由函数判断下一步去哪。LangGraph 的 `Command(goto=..., update=...)` 允许节点在自己的代码里一口气同时改状态并指明下一站，特别适合“先分类打标、再分流”的场景。",
                "result_summary": "分数 ≥ 80 自动打上 `high` 标签并跳到高分路径，低于 80 打上 `low` 标签并跳到低分路径。",
                "explain": [
                    {"target": "Command(goto='high_path', update={'tag': 'high'})", "text": "把“修改状态字段”和“跳转到目标节点”合成一个返回值，不用在图外再额外写 `add_conditional_edges`。"},
                    {"target": "返回类型注解 Command[Literal['high_path', 'low_path']]", "text": "这个类型注解不只是给编辑器看的——LangGraph 在画流程图和校验拓扑时，正是靠它知道这个节点可能会跳去哪两个目标。"},
                    {"target": "何时选 Command vs 条件边", "text": "如果路由决策和状态更新紧密绑在一起（或者跨子图跳转），用 `Command` 更利落；如果希望图的连线全集中在 `build_graph()` 一目了然，传统条件边更清晰。"},
                ],
                "modify": [
                    {"change": "增加一档“中等分数（60–79）”分支", "how": "新增 `mid_path` 节点，把 `Literal` 加上 `'mid_path'`，并在 `triage` 里补上对应的 `elif score >= 60:` 返回。"},
                    {"change": "某些情况下直接提前结束整条流程", "how": "返回 `Command(goto=END, update={'result': '直接跳过'})` 即可直达终点。"},
                ],
                "limits": "`goto` 指定的节点名必须是图里已经用 `add_node` 注册过的名字（或 `END`），写错名字会在运行期直接报错。",
            },
            "conditional-intent-router": {
                "title": "按用户问题意图自动分流：问政策进 FAQ，其余转人工工单",
                "goal": "客服机器人不能把所有问题都丢给同一套逻辑处理。本案例用 `add_conditional_edges`（条件分支边）实现一个意图路由器：检查用户消息里有没有“政策”二字，命中就走自助 FAQ，没命中就转人工工单。",
                "result_summary": "两次调用分别命中“退货政策”走 FAQ 节点，以及普通求助走人工工单节点，各打印对应处理结果。",
                "explain": [
                    {"target": "route_intent(state) 路由裁判函数", "text": "它不修改任何状态数据，只负责看一眼当前状态，然后返回一个字符串标签（`'faq'` 或 `'ticket'`）告诉图下一步走哪条路。"},
                    {"target": "add_conditional_edges(START, route_intent, ...)", "text": "把裁判函数挂在入口 `START` 后面，根据裁判返回的字符串把流程动态导向 `faq_node` 或 `ticket_node`。"},
                    {"target": "两条分支各自收口到 END", "text": "无论走哪条岔路，处理完后都连向 `END`，确保无论输入什么内容都能正常结束并返回 `result`。"},
                ],
                "modify": [
                    {"change": "把关键词判断升级成大模型意图分类", "how": "在 `route_intent` 前加一个 LLM 分类节点把意图写进 `state['intent']`，路由函数只读取 `state['intent']` 做分流。"},
                    {"change": "新增第三条“查物流”分支", "how": "在 `route_intent` 里多判断 `'物流' in state['text']`，并注册 `shipping_node` 接进条件映射表。"},
                ],
                "limits": "关键词匹配仅用于演示条件路由机制，面对同义词（比如“怎么退钱”没写“政策”二字）会误判，生产环境建议改用小模型分类或结构化规则表。",
            },
            "interrupt-approve-refund": {
                "title": "高风险操作先暂停等人工审批（interrupt），批准后再真正执行退款",
                "goal": "让 AI 自动帮客户退款听起来很酷，但真在生产环境里直接扣款没人敢放心。LangGraph 的 `interrupt()` 能让流程跑到退款前自动“刹车暂停”，把金额和动作抛给人工审核，等人类确认后再用 `Command(resume='approve')` 从断点无缝继续。",
                "result_summary": "第一次运行在审批节点暂停并亮出待审金额，传入人工批准指令恢复后，顺利执行退款并输出 `status=refunded:金额`。",
                "explain": [
                    {"target": "decision = interrupt({'action': 'refund', ...})", "text": "程序一执行到 `interrupt(...)` 就会立刻暂停并存档，把括号里的待审信息打包放进返回结果的 `__interrupt__` 字段里，供前端弹窗给人工看。"},
                    {"target": "Command(resume='approve') 恢复续跑", "text": "人工点下“同意”后，程序拿着同一个 `thread_id` 再次 `invoke(Command(resume='approve'), config)`，之前传进去的 `'approve'` 就会变成 `decision` 的返回值，流程继续往下走。"},
                    {"target": "必须挂 Checkpointer 且把副作用放后续节点", "text": "`interrupt` 恢复时会从被中断那个节点的开头重新执行一遍，所以真正的扣款/发邮件等副作用一定要放在后面的 `execute_refund` 节点里，防止重复执行。"},
                ],
                "modify": [
                    {"change": "测试人工“拒绝退款”分支", "how": "把恢复指令改成 `Command(resume='reject')`，观察后续节点跳过退款并记录拒绝状态。"},
                    {"change": "只对超过 500 元的大额退款才暂停人工审批", "how": "在 `ask_approval` 里加上 `if state['amount'] <= 500: return {'status': 'approve'}`，小额直接自动放行。"},
                ],
                "limits": "本例用 `InMemorySaver` 演示，进程退出后断点就丢了；真实业务审批通常跨几小时甚至几天，必须换用持久化数据库存档器，并做好审批人鉴权和退款接口幂等防重。",
            },
            "map-reduce-send": {
                "title": "按列表长度动态派发并行任务（Send），再自动汇总并挑出最佳结果",
                "goal": "如果你要给一批数量不固定的主题（比如这次 3 个、下次 10 个）分别生成内容，最后再挑出最好的一条，没法提前把图画死成固定几条线。本案例用 `Send` 在运行时按列表长度动态派发并行工人，汇总后再统一评优。",
                "result_summary": "为“猫、狗、鱼”三个主题动态并行生成 3 条笑话，自动汇总进 `jokes` 列表后选出一条 `best_joke`。",
                "explain": [
                    {"target": "Send('worker_node', {'topic': t}) 动态派单", "text": "路由函数返回一个 `Send` 列表，输入有几个主题就瞬间派生出几个并行运行的工人实例，每个工人只拿自己分到的那一个主题干活。"},
                    {"target": "Annotated[list[str], operator.add] 自动汇流（Reduce）", "text": "多个并行工人同时返回 `{'jokes': [一条笑话]}`，LangGraph 通过 `operator.add` 把它们安全拼接成一个完整列表，不会互相覆盖。"},
                    {"target": "全部工人完工后再进入评优节点", "text": "汇聚节点会自动等所有 `Send` 出去的工人都交卷后才启动，一次性拿到全部候选挑出最佳结果。"},
                ],
                "modify": [
                    {"change": "把查表笑话换成真实大模型并行写多版文案", "how": "在工人节点里调用 LLM 接口为每个角度生成文案，汇聚节点再让大模型打分选出最佳版本。"},
                    {"change": "给列表多加两个主题看动态扩展效果", "how": "往 `JOKE_TABLE` 和输入 `topics` 里再添两个词，图结构一行代码都不用改就会自动并行跑 5 路。"},
                ],
                "limits": "如果输入列表有几百项，全部同时 `Send` 出去可能瞬间触发外部大模型 API 限流，实际使用时建议分批或配合限流器；如果分支数是固定已知的（如固定查 2 项），用固定并行边更简单。",
            },
            "parallel-fan-out-join": {
                "title": "同时并行检查“库存”和“配送时效”，两路汇总后再输出一条结论",
                "goal": "下单前既要查仓库有没有货，又要算快递几天能到——这两件事互不依赖，如果串行等完一个再查另一个白白浪费时间。本案例用多条固定边让两个节点同时起跑（fan-out），都完成后自动汇合到 `join` 节点（fan-in）拼出最终摘要。",
                "result_summary": "库存检查与配送检查在同一轮并行完成，汇合节点输出同时包含两项结论的完整摘要。",
                "explain": [
                    {"target": "从 START 同时连出两条边（扇出 fan-out）", "text": "`add_edge(START, 'check_stock')` 和 `add_edge(START, 'check_delivery')` 让两个检查节点在同一个执行步里同时启动。"},
                    {"target": "两个节点各自写不同字段，避免写冲突", "text": "`check_stock` 只更新 `stock_note`，`check_delivery` 只更新 `shipping_note`，互不踩脚；如果需要写同一个列表字段，则要给它配 `operator.add` 合并器。"},
                    {"target": "多路汇入同一个 join 节点（扇入 fan-in）", "text": "把两条分支都连向 `join` 节点，LangGraph 会自动等两边都跑完才触发 `join`，保证汇总时两个字段都已经就位。"},
                ],
                "modify": [
                    {"change": "再并行加一路“优惠券可用性检查”", "how": "新增 `check_coupon` 节点与 `coupon_note` 状态字段，从 `START` 连过去再连进 `join` 即可。"},
                    {"change": "处理分支数量不固定的动态列表", "how": "固定边只适合已知几个分支；数量随输入变化时改用 `Send` 案例里的 map-reduce 模式。"},
                ],
                "limits": "并行节点如果同时返回了同一个没有合并器（reducer）的普通字段，LangGraph 会报并发写冲突错误；务必让并行分支写不同字段或显式定义合并规则。",
            },
            "retry-until-pass": {
                "title": "搭建“生成 → 评审 → 不合格打回重写”的自动纠错循环（带上限防死循环）",
                "goal": "AI 写文案、写代码时第一版往往不够完善，常见套路是让另一个评审步骤打分，不过关就退回去改。本案例用条件边把 `generate` 和 `evaluate` 连成回路，并设置最大重试次数（`MAX_ATTEMPTS = 4`），防止永远达不到要求卡死在死循环里。",
                "result_summary": "草稿经过几轮自动改进后达到质量标准（含“完成”且长度 ≥ 8），打印最终草稿、尝试次数与评审意见。",
                "explain": [
                    {"target": "generate → evaluate → 条件边回跳", "text": "每次生成完草稿交给评审节点检查；条件边看 `passed` 为 `False` 且还没超次，就把箭头指回 `generate` 再改一版。"},
                    {"target": "MAX_ATTEMPTS = 4 硬性熔断上限", "text": "凡是带循环的 Agent 图，都必须有明确的退出上限（或在 `invoke` 时配 `recursion_limit`），否则模型一旦反复改不对就会无限烧 Token。"},
                    {"target": "把评审意见（critique）传回下一轮", "text": "评审节点把“哪里不合格”写进 `state['critique']`，下一轮生成就能照着意见定向修改，而不是盲目重抽。"},
                ],
                "modify": [
                    {"change": "把规则检查换成真实大模型评审或代码单测", "how": "在 `evaluate` 里跑 `pytest` 或让 LLM 按评分标准返回是否通过，把报错日志写进 `critique` 喂回 `generate`。"},
                    {"change": "模拟达到最大次数仍未通过时的兜底退出", "how": "把 `MAX_ATTEMPTS` 调小成 `2`，观察循环在 2 次后安全停止而不会死循环。"},
                ],
                "limits": "本例用简单字符串规则演示循环控制结构；在真实大模型循环里，除了次数上限，通常还要加总耗时或 Token 预算上限。",
            },
            "stream-updates": {
                "title": "用 stream_mode='updates' 实时追踪每跑完一个节点改了哪些状态",
                "goal": "当工作流有五六个耗时步骤时，直接调 `invoke()` 终端会干等好几秒毫无动静，既不利于前端展示“正在执行第 2 步…”，出问题也不好排查。改用 `stream(..., stream_mode='updates')`，每跑完一个节点就会立刻吐出这一步的增量结果。",
                "result_summary": "依次实时打印 `step_a`、`step_b`、`step_c` 三个节点的增量更新字典，最后与完整 `invoke` 结果对照一致。",
                "explain": [
                    {"target": "stream_mode='updates'（只看每步改了啥）", "text": "每完成一个节点就产出一个 `{节点名: 该节点返回的增量字典}`，体积小、定位清晰，最适合给前端推送“步骤进度条”。"},
                    {"target": "对比 stream_mode='values'（看每步后的全量状态）", "text": "如果你想每步都拿到整张流转单的完整快照，只需把参数换成 `stream_mode='values'` 即可。"},
                    {"target": "同一张图同时支持 invoke 和 stream", "text": "不需要为流式输出重写任何节点代码，编译好的同一个 `app` 既可以一次跑完 `invoke`，也可以逐步监听 `stream`。"},
                ],
                "modify": [
                    {"change": "每步打印完整状态而不是只打印增量", "how": "把 `stream_mode='updates'` 改成 `stream_mode='values'` 对比输出差异。"},
                    {"change": "在 Web 后端把每个节点的完成事件推给前端 SSE", "how": "在 FastAPI 的流式接口里遍历 `for chunk in app.stream(..., stream_mode='updates'): yield ...`。"},
                ],
                "limits": "`stream_mode='updates'` 汇报的是“节点完成”级别的进度，不是大模型逐字吐字（token 级流式需改用 `stream_mode='messages'`）。",
            },
            "tool-node-weather": {
                "title": "用内置 ToolNode 跑通“决策 → 调天气工具 → 拿结果回答”的经典 Agent 循环",
                "goal": "几乎所有能干活的 AI Agent 核心都是一个循环：模型决定要调什么工具 → 执行工具拿到真实数据 → 把结果塞回对话让模型整理出最终答复。本案例用 LangGraph 官方预置的 `ToolNode` 跑通这套标准回路（决策节点用确定性规则模拟，无需 API Key 即可本地跑通）。",
                "result_summary": "决策节点发起查北京天气的工具调用，`ToolNode` 执行 `get_weather` 返回晴 15°C，最终回到决策节点输出完整中文答复。",
                "explain": [
                    {"target": "ToolNode([get_weather]) 省去手写工具分发器", "text": "以前需要自己写 `if/else` 解析 `tool_calls`、找对应函数、捕获报错再包成 `ToolMessage`；现在把工具列表丢给 `ToolNode`，它全自动帮你干完。"},
                    {"target": "Annotated[list, add_messages] 对话历史累加", "text": "用 `add_messages` 合并器管理消息列表，确保用户提问、模型发起的 `AIMessage(tool_calls=...)`、工具返回的 `ToolMessage` 按先后顺序完整串联。"},
                    {"target": "工具执行完必须指回决策节点", "text": "图里有一条回边 `tools → agent`：工具查完数据后交回决策节点，决策节点看到工具结果已经齐了，就不再发 `tool_calls`，直接走 `END` 给出最终回答。"},
                ],
                "modify": [
                    {"change": "把模拟决策节点换成真实大模型（如 Ollama 或 OpenAI）", "how": "用 `llm.bind_tools([get_weather])` 替换模拟决策逻辑，其余 `ToolNode` 和条件边连线完全不用改。"},
                    {"change": "再多挂一个工具（比如查汇率或计算器）", "how": "用 `@tool` 再定义一个函数，一起放进 `ToolNode([get_weather, calc])` 列表中即可。"},
                ],
                "limits": "本案例中的决策节点是确定性规则模拟、天气数据是内置字典，旨在零成本演示 `ToolNode` 循环架构；切换真实本地模型时需确保该模型支持原生 Tool Calling。",
            },
        },
    },
    "agent-workflows/mcp": {
        "taxonomy": [
            {
                "id": "server",
                "name": "搭建 MCP 服务端（对外提供能力）",
                "description": "用 `MCPServer` 把本地函数和可复用提示词包装成标准 MCP 服务，让任何支持 MCP 的 AI 客户端都能即插即用。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["basics", "最小服务端入门"],
                    ["compose", "提供可复用 Prompt 模板"],
                ],
            },
            {
                "id": "client",
                "name": "用客户端连接并发现/调用能力",
                "description": "连接一个 MCP 服务端，先自动发现它提供了哪些工具及参数格式，再真正发起调用拿回结果。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["discover", "列出所有工具与参数要求"],
                    ["invoke", "调用工具并读取返回结果"],
                ],
            },
            {
                "id": "transport",
                "name": "本机子进程连接方式（stdio 传输）",
                "description": "复现 Claude Desktop、Cursor 等桌面端最常用的本地对接方式：直接拉起 Python 子进程通过标准输入输出通信。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["stdio", "stdio 子进程启动与通信"],
                ],
            },
            {
                "id": "tools",
                "name": "同一服务挂载多个协作工具",
                "description": "在一个 MCP 服务端里同时注册多个工具，让客户端按需连续调用完成组合任务。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["multi", "多工具注册与连调"],
                ],
            },
            {
                "id": "resources",
                "name": "对外暴露只读文档与数据资源（Resource）",
                "description": "用类似网址的 `doc://...` 地址把说明文档、笔记或配置暴露成只读资源，方便宿主直接塞进模型上下文。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["read", "固定地址与动态模板资源"],
                ],
            },
            {
                "id": "common",
                "name": "错误处理与底层会话生命周期",
                "description": "学会让工具失败优雅地反馈给模型自行纠错（`ToolError`），并看清底层会话从握手到关闭的完整流程。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["errors", "优雅返回工具错误（ToolError）"],
                    ["session", "完整会话握手与关闭流程"],
                ],
            },
        ],
        "cases": {
            "client-call-tool": {
                "title": "用 MCP 客户端调用计算器 add 工具，同时读出文本与结构化结果",
                "goal": "很多初学者拿到 `call_tool` 的返回值时，搞不清 `content`、`structured_content` 和 `is_error` 各自是干嘛的。本案例通过子进程拉起计算器服务端并调用 `add(19, 23)`，把这三部分字段拆解展示清楚。",
                "result_summary": "成功调用 `add(19, 23)`，打印出给模型看的文本结果、给程序用的结构化结果以及 `is_error=False`。",
                "explain": [
                    {"target": "result.content（给大模型读的内容块）", "text": "是一个内容块列表（最常见是 `TextContent`），里面装着方便大模型直接理解的自然语言或文本结果。"},
                    {"target": "result.structured_content（给程序代码用的结构化数据）", "text": "直接给你原生字典/数值结构，应用层代码想做二次计算或存数据库时不用再去正则表达式抠字符串。"},
                    {"target": "务必先检查 result.is_error", "text": "MCP 协议里，工具执行失败（甚至传了不存在的工具名）通常不会直接抛 Python 异常，而是把 `is_error` 标成 `True` 返回给你，所以业务代码一定要检查它。"},
                ],
                "modify": [
                    {"change": "改成调用同一计算器服务里的其他运算（如乘法或除法）", "how": "把 `call_tool('add', {'a': 19, 'b': 23})` 里的工具名换成 `'multiply'` 或 `'divide'`。"},
                    {"change": "测试传入不存在的工具名会发生什么", "how": "把 `'add'` 改成 `'nonexistent'`，观察程序不会崩，但 `result.is_error` 会变成 `True`。"},
                ],
                "limits": "工具参数名和类型必须严格符合服务端声明的 `input_schema`，漏传必填字段或传错类型会被服务端以错误结果打回。",
            },
            "client-list-tools": {
                "title": "连接 MCP 服务端后，自动发现它有哪些工具以及每个工具怎么传参",
                "goal": "MCP 最大的好处是“即插即用”：客户端不需要提前把服务端有什么函数写死在代码里，连上之后调一句 `list_tools()`，就能自动拿回所有工具的名字、功能说明和参数说明书（JSON Schema），直接喂给大模型用。",
                "result_summary": "列出计算器服务端暴露的全部 4 个工具的名称、中文/英文说明以及各自的参数 Schema。",
                "explain": [
                    {"target": "await client.list_tools()（能力自发现）", "text": "客户端向服务端发起目录查询，拿回所有可用工具的元数据清单，大模型正是靠这份清单知道自己能干什么。"},
                    {"target": "tool.description 与 tool.input_schema", "text": "`description` 来自服务端函数里的文档字符串（docstring），写得越清楚大模型越不容易调错；`input_schema` 则是从 Python 类型注解自动生成的 JSON Schema 参数规范。"},
                    {"target": "StdioServerParameters 自动托管子进程", "text": "只要告诉客户端用什么命令启动服务端脚本，`async with Client(params)` 会自动拉起子进程、完成协议握手，并在结束时自动清理进程。"},
                ],
                "modify": [
                    {"change": "把拿到的 MCP 工具清单转成 OpenAI/Anthropic 的 tools 参数", "how": "遍历 `result.tools`，把 `tool.name`、`tool.description` 和 `tool.input_schema` 映射成目标模型 SDK 要求的工具定义字典即可。"},
                    {"change": "只筛选名字以特定前缀开头的工具", "how": "在循环里加一句 `if tool.name.startswith('calc_'):`。"},
                ],
                "limits": "`list_tools()` 只拉取工具说明书（元数据），不会真正执行任何工具函数；如果服务端在运行中动态增删了工具，需要重新拉取或监听变更通知。",
            },
            "define-echo-tool": {
                "title": "10 行代码写出第一个 MCP 服务端，并在同一进程里立刻测通",
                "goal": "MCP（Model Context Protocol）是 AI 领域的“USB-C 接口标准”，让你写一次工具就能给各种 AI 助手复用。本案例用最简 `@mcp.tool()` 注册一个原样复读的 `echo` 工具，并直接用内存里的 `Client(mcp)` 秒速自测，连子进程都不用起。",
                "result_summary": "确认服务端声明了 `tools` 能力，列出 `echo` 工具，并成功调用拿回原样字符串。",
                "explain": [
                    {"target": "mcp = MCPServer('MinimalEcho') 与 @mcp.tool()", "text": "给普通 Python 函数加上 `@mcp.tool()` 装饰器，SDK 会自动读取函数名、参数类型（`message: str`）和 docstring，把它包装成标准 MCP 工具。"},
                    {"target": "async with Client(mcp)（进程内直连自测）", "text": "直接把 `mcp` 对象传给 `Client`，无需启动外部子进程或网络端口，写单元测试和快速验证功能逻辑极其顺手。"},
                    {"target": "client.server_capabilities 能力协商", "text": "握手完成后，客户端会自动知道这个服务端支持哪些能力模块（例如这里只开启了 `tools`，没开启 `resources`）。"},
                ],
                "modify": [
                    {"change": "给 `echo` 加一个可选参数 `uppercase: bool = False`", "how": "在函数签名里加上带默认值的参数，`input_schema` 会自动把它标成非必填参数。"},
                    {"change": "把这个服务改成可供 Claude Desktop / Cursor 连接的独立进程", "how": "在文件末尾加上 `if __name__ == '__main__': mcp.run()`（默认走 stdio 传输，参见 `stdio-echo-tool-server` 案例）。"},
                ],
                "limits": "进程内 `Client(mcp)` 模式虽然调试飞快，但测不出子进程环境变量隔离、路径权限以及误用 `print()` 污染标准输出（stdout）等真实部署问题。",
            },
            "define-resource-text": {
                "title": "用 @mcp.resource 暴露只读文档和动态笔记，供客户端按地址读取",
                "goal": "在 MCP 里，**Tool（工具）** 是给模型主动调用去“干活”的，而 **Resource（资源）** 是给应用/用户按地址读取、塞进模型上下文的“只读资料”（比如项目 README、配置或某篇笔记）。本案例同时演示固定地址和带参数的模板地址。",
                "result_summary": "成功列出固定资源与模板资源，并分别读出 `doc://readme` 和动态生成的 `doc://notes/stdio` 内容。",
                "explain": [
                    {"target": "@mcp.resource('doc://readme') 固定地址资源", "text": "像给本地文档配了一个专属网址一样，任何客户端只要请求 `doc://readme`，就能读到最新的纯文本内容，适合暴露静态说明或配置文件。"},
                    {"target": "@mcp.resource('doc://notes/{topic}') 动态模板资源", "text": "地址里带 `{topic}` 占位符，当客户端读取 `doc://notes/stdio` 时，框架会自动把 `'stdio'` 提取出来传给函数的 `topic` 参数，按需动态生成内容。"},
                    {"target": "Resource 为什么不直接全做成 Tool？", "text": "Resource 明确约定“只读、无副作用”，宿主软件（如编辑器里的 `@引用` 下拉框）可以放心提前展示目录和预加载内容，不用担心误触发写库或扣费。"},
                ],
                "modify": [
                    {"change": "暴露一个返回 JSON 配置的资源", "how": "把 `mime_type` 改成 `'application/json'`，函数返回 `json.dumps(config, ensure_ascii=False)`。"},
                    {"change": "按路径读取本地真实 Markdown 笔记文件", "how": "在 `notes(topic)` 里配合 `pathlib` 安全拼接路径（注意防 `../` 越权）再 `read_text()` 返回。"},
                ],
                "limits": "按照 MCP 规范，Resource 必须保持只读无副作用；凡是会修改文件、发请求或写数据库的操作，都应该做成 `@mcp.tool()` 而不是 Resource。",
            },
            "multi-tool-calculator": {
                "title": "在同一个 MCP 服务端注册加、乘、除多个工具并连续调用",
                "goal": "实际业务中一个 MCP 服务端通常会打包一整套相关工具（比如“数据库工具箱”或“计算器工具箱”），而不是每个函数单起一个进程。本案例在一个 `MCPServer` 上同时挂载 `add`、`multiply`、`divide` 三个工具，演示一次连接连续调用。",
                "result_summary": "列出全部 3 个计算工具，并依次算出 `2+3=5`、`5*6=30`、`20/4=5` 的结构化结果。",
                "explain": [
                    {"target": "一个 MCPServer 挂多个 @mcp.tool()", "text": "所有工具共享同一个服务实例和同一条连接通道，客户端连一次就能调用全部工具，省去反复拉起进程的开销。"},
                    {"target": "清晰的类型注解（a: float, b: float -> float）", "text": "参数和返回值都标明类型后，SDK 会自动生成严格的参数校验规则，并把计算结果放进 `structured_content` 里返回。"},
                    {"target": "按业务域划分服务粒度", "text": "把紧密相关的几个工具放在同一个服务里最便于维护；但单个服务工具太多（比如超过 30 个）会占用大量模型上下文，建议按领域拆分成多个小服务。"},
                ],
                "modify": [
                    {"change": "给 `divide` 加上“除数为 0”的友好错误提示", "how": "在 `divide` 里判断 `if b == 0: raise ToolError('除数不能为 0')`，让模型看懂原因后自行修正。"},
                    {"change": "增加一个接收列表求平均值的工具", "how": "新增 `@mcp.tool() def average(nums: list[float]) -> float:`，SDK 同样能自动生成数组类型 Schema。"},
                ],
                "limits": "本例用进程内 `Client(mcp)` 演示多工具组织方式；如果准备接入外部桌面端 AI 客户端，仍需通过 `stdio` 或 HTTP/Streamable HTTP 传输对外启动。",
            },
            "prompt-template-server": {
                "title": "用 @mcp.prompt 提供可复用提示词模板，填完参数一键生成标准指令",
                "goal": "团队里常有一些打磨好的固定指令（比如“按安全与性能重点做代码审查”、“翻译成专业中文”），每次手动复制粘贴既麻烦又容易漏细节。用 MCP 的 **Prompt（提示词模板）** 把它们集中托管在服务端，前端界面就能直接下拉选用并填表渲染。",
                "result_summary": "列出服务端提供的全部 Prompt 模板，并填入参数渲染出 `code_review` 对应的 `role=user` 消息文本。",
                "explain": [
                    {"target": "@mcp.prompt(title='代码审查')", "text": "把返回提示词文本的 Python 函数注册成标准模板；函数参数（`language`、`focus`）会自动变成客户端界面上要用户填写的表单字段。"},
                    {"target": "list_prompts() + get_prompt(name, arguments)", "text": "客户端先发现有哪些可用模板，用户选中某一项并填完参数后，调用 `get_prompt` 就能拿到拼装好的标准消息列表，直接发给大模型。"},
                    {"target": "Prompt 与 Tool、Resource 的区别", "text": "Tool 由模型决定调用，Resource 由应用加载上下文，而 Prompt 通常是**用户主动触发**的快捷指令入口（比如编辑器里的 `/code_review` 斜杠命令）。"},
                ],
                "modify": [
                    {"change": "渲染第二个带默认值的 `translate` 模板", "how": "调用 `await client.get_prompt('translate', {'text': 'Hello world'})`，不传 `target` 时会自动使用默认的 `'zh-CN'`。"},
                    {"change": "让模板一次性返回多轮示例对话（few-shot）", "how": "让 `@mcp.prompt()` 函数返回包含多条 `UserMessage` 和 `AssistantMessage` 的列表，而不只是单条字符串。"},
                ],
                "limits": "Prompt 模板只用来生成交给模型的消息文本，不要在 Prompt 函数里执行修改文件、下单等有副作用的业务操作。",
            },
            "session-lifecycle": {
                "title": "拆解 MCP 客户端完整生命周期：拉起进程 → 握手 → 查工具 → 调用 → 关闭",
                "goal": "平时用高阶的 `async with Client(params)` 很省心，但一旦遇到连接超时或握手失败，不知道底层卡在哪一步就很难排查。本案例用底层 `stdio_client` + `ClientSession` 把完整 5 步显式摊开，让你彻底看懂幕后原理。",
                "result_summary": "按顺序清晰打印子进程启动、打开会话、完成 `initialize` 握手、列出工具、两次调用工具以及优雅关闭全过程。",
                "explain": [
                    {"target": "第 1 层：stdio_client(params) 建立传输管道", "text": "负责按给定命令把本地服务端脚本作为子进程拉起来，并返回一对异步读写通道 `(read, write)`。"},
                    {"target": "第 2 层：ClientSession(read, write) + session.initialize()", "text": "在管道之上建立 JSON-RPC 会话，必须先调 `await session.initialize()` 完成协议版本与能力协商，之后才能调 `list_tools` 或 `call_tool`。"},
                    {"target": "双层 async with 保证优雅退出", "text": "退出上下文块时先关闭会话、再关闭管道并回收子进程，避免在后台留下关不掉的僵尸 Python 进程。"},
                ],
                "modify": [
                    {"change": "给握手阶段加上 5 秒超时保护", "how": "用 `anyio.fail_after(5): await session.initialize()` 包住握手调用，防止服务端卡死导致客户端无限挂起。"},
                    {"change": "打印握手返回的服务端版本号与协议版本", "how": "接住 `init_res = await session.initialize()`，打印 `init_res.serverInfo` 和 `init_res.protocolVersion`。"},
                ],
                "limits": "低阶 `ClientSession` 更适合写自定义网关、中间件或深度排错；日常应用开发直接用高阶 `Client` 更简洁，也更不容易漏写 `initialize()`。",
            },
            "stdio-echo-tool-server": {
                "title": "像桌面 AI 客户端一样，通过 stdio 子进程启动本地 MCP 服务并调用工具",
                "goal": "Claude Desktop、Cursor 等桌面端连接本地 Python MCP 工具时，并不是开一个 HTTP 端口，而是直接把你的 `.py` 文件当子进程启动，通过标准输入输出（stdin/stdout）互发 JSON-RPC 消息。本案例在本地完整复现这套真实链路。",
                "result_summary": "成功拉起独立子进程 `_servers/echo_server.py`，打印服务端名称、工具清单及 `echo` 返回的中文原文。",
                "explain": [
                    {"target": "StdioServerParameters(command=sys.executable, args=[str(SERVER)])", "text": "用 `sys.executable` 确保子进程和当前脚本用的是同一个 Python 虚拟环境（不会找不到 `mcp` 包），把服务端脚本路径放进 `args`。"},
                    {"target": "stdin / stdout 专供 MCP 协议通信", "text": "客户端往子进程的 `stdin` 写请求、从 `stdout` 读响应——因此**绝对不能**在 stdio 服务端代码里随手写 `print('调试信息')`，否则会把协议数据流冲乱直接报错！"},
                    {"target": "真实隔离测试", "text": "相比进程内直连，这种启动方式能真实检验子进程的导入路径、依赖环境和退出回收是否健康。"},
                ],
                "modify": [
                    {"change": "在服务端代码里安全地打调试日志", "how": "改成往标准错误输出写：`print('debug...', file=sys.stderr)`，或者配置 Python `logging` 输出到 `sys.stderr` / 日志文件。"},
                    {"change": "给子进程传入专属环境变量（如 API Key 或数据目录）", "how": "在 `StdioServerParameters` 里传入 `env={**os.environ, 'MY_DATA_DIR': '/tmp/data'}`。"},
                ],
                "limits": "`stdio` 传输只适合“同一台电脑上的本机父子进程通信”；如果要跨机器部署给团队多人共用，需改用 MCP 的 Streamable HTTP 传输模式。",
            },
            "tool-error-handling": {
                "title": "用 ToolError 优雅报告工具失败，让大模型看懂报错原因并自己纠错",
                "goal": "当大模型查一本目录里没有的书时，如果你让服务端直接崩掉或抛出一堆底层堆栈，整个对话就中断了。在 MCP 工具里抛出 `ToolError('目录中没有书名 ...')`，协议会把它包装成 `is_error=True` 的友好消息发回给模型，模型看懂后就能换个词重试或礼貌告知用户。",
                "result_summary": "查存在的《Dune》正常返回作者；查不存在的《Solaris》以及调用未知工具时，客户端都不崩，而是拿到 `is_error=True` 与清晰错误说明。",
                "explain": [
                    {"target": "raise ToolError(...)（面向模型的业务错误）", "text": "专门用于“参数查不到、输入格式不对、余额不足”这类模型可以理解甚至自行修正的失败；错误文案会原封不动传回给模型阅读。"},
                    {"target": "客户端拿到 is_error=True 而不是抛异常", "text": "调用方的 `await client.call_tool(...)` 依然正常返回结果对象，只是 `result.is_error` 为 `True`、`result.content` 里装着你写的错误提示。"},
                    {"target": "未知工具名同样返回 is_error=True", "text": "如果模型产生幻觉编造了一个根本不存在的工具名，服务端也会用同样的 `is_error=True` 机制温和拒绝，不会把整个会话弄断。"},
                ],
                "modify": [
                    {"change": "在报错文案里顺便提示模型“有哪些合法书名可选”", "how": "把报错改成 `raise ToolError(f'未找到 {title!r}，当前可选书目：{list(CATALOG)}')`，能大幅提高模型自我纠错成功率。"},
                    {"change": "区分“参数错”与“系统配置坏了”", "how": "业务/参数问题抛 `ToolError` 让模型处理；数据库连不上或缺少密钥等运维级故障应记日志并按需抛协议错误或中止。"},
                ],
                "limits": "不要把敏感的内部数据库密码、完整堆栈路径直接塞进 `ToolError` 文案里，因为这段文字会被送进大模型上下文甚至展示给终端用户。",
            },
        },
    },
    "agent-workflows/pydantic-ai": {
        "taxonomy": [
            {
                "id": "agents",
                "name": "创建第一个 Agent 与动态提示词",
                "description": "不写复杂样板代码，几行拉起一个带角色设定的 AI 助手，并按当前用户动态拼装系统提示词。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["basic", "最简问答 Agent"],
                    ["prompts", "按上下文动态生成提示词"],
                ],
            },
            {
                "id": "tools",
                "name": "给 Agent 挂载可调用的外部工具",
                "description": "用 `@agent.tool` 把普通 Python 函数变成 AI 工具，实现查天气以及多工具组合查订单估运费。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["single", "单个工具调用"],
                    ["multi", "多个工具串联协作"],
                ],
            },
            {
                "id": "structured",
                "name": "强制返回严格校验的结构化数据",
                "description": "把 Pydantic 数据模型设为输出类型，让模型吐出的客服工单天然带字段校验，不合法自动重试。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["extract", "文本提取成结构化模型"],
                ],
            },
            {
                "id": "deps",
                "name": "运行时安全注入用户信息与服务（依赖注入）",
                "description": "用 `deps_type` 和 `RunContext` 把当前登录用户、数据库连接等运行时资料传给工具，不用硬塞进提示词。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["context", "用 RunContext 读取运行依赖"],
                ],
            },
            {
                "id": "streaming",
                "name": "边生成边展示的流式输出",
                "description": "用 `run_stream_sync` 实时接收模型吐出的每一小段文字，兼顾打字机体验与完整文本收集。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["text", "逐段接收文本流"],
                ],
            },
            {
                "id": "multi",
                "name": "多 Agent 分工委派",
                "description": "让负责把关的“父 Agent”通过工具调用专门干活的“子 Agent”，实现生成与挑选分工。",
                "color": "lime",
                "kind": "outcome",
                "groups": [
                    ["delegation", "父 Agent 委派子 Agent"],
                ],
            },
            {
                "id": "common",
                "name": "接本地模型与零费用离线自测",
                "description": "显式对接本地 Ollama（OpenAI 兼容接口），以及用内置 `TestModel` 不花一分钱跑通全链路冒烟测试。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["models", "对接本地 Ollama 兼容端点"],
                    ["testing", "用 TestModel 零费用本地测试"],
                ],
            },
        ],
        "cases": {
            "agent-to-agent-handoff": {
                "title": "多 Agent 分工：父 Agent 通过工具委派子 Agent 批量写笑话，再自己挑最好的",
                "goal": "把所有要求塞给同一个大模型往往顾此失彼。PydanticAI 推荐一种非常干净的多 Agent 模式：把“子 Agent”包进一个普通 `@agent.tool` 函数里，让“父 Agent”按需调用它生成候选内容，父 Agent 自己只专注评审和最终输出。",
                "result_summary": "父 Agent 调用子 Agent 获取多条中文冷笑话候选，最终挑选并打印一条最佳笑话。",
                "explain": [
                    {"target": "在父 Agent 的工具函数里 await 子 Agent.run(...)", "text": "不需要复杂的消息总线，父 Agent 把子 Agent 当成一个会思考的高级工具来调用，代码结构非常直观。"},
                    {"target": "透传 usage=ctx.usage 统一统计总用量", "text": "把父级上下文的 `ctx.usage` 传给子 Agent 后，两边加起来一共花了多少 Token 和请求次数会自动合并记账，还能一起受 `UsageLimits` 预算保护。"},
                    {"target": "两层各用不同角色指令（甚至不同模型）", "text": "可以让便宜快模型当子 Agent 大量生成初稿，再让更聪明的大模型当父 Agent 挑出精品，兼顾成本与质量。"},
                ],
                "modify": [
                    {"change": "给父子 Agent 分别配不同模型（例如便宜模型生成 + 强模型筛选）", "how": "初始化 `joke_generation_agent` 和 `joke_selection_agent` 时分别传入不同的 `model` 实例即可。"},
                    {"change": "防止委派循环失控无限烧钱", "how": "在 `run` / `run_sync` 调用时传入 `usage_limits=UsageLimits(request_limit=5)`，超过 5 次模型请求直接熔断。"},
                ],
                "limits": "多 Agent 委派至少会触发 2 次以上模型调用，延迟和费用都会翻倍；本地小参数模型在多轮委派和遵循严格格式上容易不稳定，简单任务不必强行拆分多 Agent。",
            },
            "deps-context-user": {
                "title": "用依赖注入（deps_type + RunContext）把当前用户信息安全传给工具",
                "goal": "做多用户产品时，工具经常需要知道“现在是谁在提问、他是什么会员等级”或者拿到数据库连接。如果把用户 ID、Token 直接拼进 Prompt，既不安全又容易被提示词注入篡改。PydanticAI 用 `deps_type` 把这些上下文从后端代码侧安全注入给工具。",
                "result_summary": "工具从 `ctx.deps` 读取到用户“米林”的 Pro 套餐资料，最终打印带用户名与套餐信息的中文确认句。",
                "explain": [
                    {"target": "@dataclass class UserDeps（定义依赖结构）", "text": "把这次运行需要的上下文（用户 ID、昵称、套餐，甚至数据库 session 或 HTTP 客户端）打包成一个带类型标注的对象，挂到 `Agent(..., deps_type=UserDeps)` 上。"},
                    {"target": "ctx: RunContext[UserDeps]（工具首参自动注入）", "text": "在 `@agent.tool` 函数里把第一个参数写成 `ctx: RunContext[UserDeps]`，运行时框架会自动把外部传进来的 `deps` 塞进来，且这段敏感依赖不会直接暴露成模型可篡改的工具入参。"},
                    {"target": "agent.run_sync(..., deps=UserDeps(...))", "text": "每次处理不同用户请求时，同一个 `agent` 全局单例只需传入不同的 `deps` 实例即可，线程/协程之间完全隔离。"},
                ],
                "modify": [
                    {"change": "在 `UserDeps` 里注入一个 `httpx.AsyncClient` 连接池", "how": "给 `UserDeps` 增加 `http: httpx.AsyncClient` 字段，工具函数里就能直接 `await ctx.deps.http.get(...)` 复用连接。"},
                    {"change": "写单元测试时替换成假数据依赖", "how": "测试时传入一个装着假用户或内存数据库的 `UserDeps` 即可，不用改动 Agent 和工具本身的任何代码。"},
                ],
                "limits": "本例的 `UserDeps` 只是内存中的示例 dataclass；真实线上系统仍需在进入 Agent 前完成登录鉴权，并避免把密钥等机密字段直接原样返回给模型输出。",
            },
            "first-agent-hello": {
                "title": "10 行代码跑通第一个 PydanticAI 中文问答助手",
                "goal": "还没挂载复杂工具和结构化校验前，先看清 PydanticAI 最精简的 3 个核心要素：选好模型（`model`）、写清角色指令（`instructions`）、调用 `agent.run_sync('你的问题')` 拿到 `result.output`。",
                "result_summary": "终端打印出 Agent 生成的一两句友好中文问候语。",
                "explain": [
                    {"target": "Agent(model, instructions=...)", "text": "`instructions` 相当于给助手的岗位说明书，告诉它用什么语言、什么语气回答；一个 `Agent` 实例创建好后可以反复复用处理无数次请求。"},
                    {"target": "agent.run_sync('你好，请打个招呼。')", "text": "同步运行入口，适合普通脚本和快速实验；如果你的项目本身是 FastAPI 或 `asyncio` 异步服务，对应改用 `await agent.run(...)` 即可。"},
                    {"target": "result.output 获取最终回答", "text": "默认输出类型为 `str`，所以 `result.output` 直接就是整理好的纯文本字符串；同时 `result.usage()` 还能查本次消耗的 Token 数。"},
                ],
                "modify": [
                    {"change": "把单轮问答变成带记忆的多轮连续对话", "how": "第二次调用时把上一轮的历史传进去：`agent.run_sync('我刚才问了啥？', message_history=result.all_messages())`。"},
                    {"change": "切换使用云端 OpenAI / Anthropic / Gemini 模型", "how": "把 `model` 参数换成官方模型字符串（如 `'openai:gpt-4o-mini'` 或 `'google-gla:gemini-2.5-flash'`）并配好对应 API Key 环境变量。"},
                ],
                "limits": "没挂任何工具时，Agent 只能靠模型自身训练知识回答，无法查询实时天气、公司内部数据或当前时间。",
            },
            "model-ollama-openai-compat": {
                "title": "显式配置 OpenAIChatModel + base_url，对接本机 Ollama 或任意兼容服务",
                "goal": "除了官方 OpenAI，现在 Ollama、vLLM、DeepSeek、硅基流动等大量本地或国产模型服务都提供“OpenAI 兼容接口（`/v1`）”。本案例演示如何用 `OpenAIProvider(base_url=...)` 显式指向本机 Ollama，以后换任何兼容端点都照此修改。",
                "result_summary": "成功连上本机 Ollama 的 `/v1` 兼容端点（或测试模式），打印连通确认句、模型名和实际请求的 `base_url`。",
                "explain": [
                    {"target": "OpenAIProvider(base_url=..., api_key=...)", "text": "把请求地址从默认 OpenAI 官网改指到本机 `http://127.0.0.1:11434/v1`（或任意兼容中转地址）；本机 Ollama 不校验真实密钥，但 SDK 通常要求传一个非空占位串如 `'ollama'`。"},
                    {"target": "OpenAIChatModel(model_name, provider=provider)", "text": "把具体模型名字和刚才配好的连接提供方组装成模型对象，再交给 `Agent(model=...)` 使用。"},
                    {"target": "一套代码无缝切换本地与云端", "text": "业务里的工具、结构化输出和依赖注入代码完全不用改，只需要改环境变量里的 `base_url` 和模型名就能自由切换后端。"},
                ],
                "modify": [
                    {"change": "改连 DeepSeek、Qwen 或公司内网的 vLLM 服务", "how": "把 `base_url` 换成对应服务的 `/v1` 端点地址，把 `api_key` 换成真实密钥，再把模型名改成对方支持的 ID。"},
                    {"change": "调低输出随机性让回答更稳定", "how": "在 `Agent(..., model_settings={'temperature': 0.1})` 里传入模型参数。"},
                ],
                "limits": "各家兼容端点的实现细节并不 100% 一致，尤其是工具调用（Tool Calling）和严格 JSON Schema 结构化输出能力，高度依赖具体底座模型本身的能力。",
            },
            "multi-tool-agent": {
                "title": "给 Agent 同时挂“查订单”和“估运费”两个工具，让它自己串联完成任务",
                "goal": "很多真实需求一步工具搞不定：比如用户只报了订单号 `ORD-1001`，想知道状态和运费——Agent 必须先调 `get_order` 查出收货城市和重量，再把查到的城市和重量传给 `estimate_shipping` 算出运费，最后合成一句话回复。本案例演示这种多工具自主接力。",
                "result_summary": "Agent 自动串联调用订单查询与运费估算两个工具，最终输出包含 `ORD-1001` 发货状态和估算运费的中文摘要。",
                "explain": [
                    {"target": "注册多个 @agent.tool 并写清各自职责", "text": "模型会根据每个工具的函数名、参数名和 docstring 自动规划调用顺序——看到 `estimate_shipping` 需要城市和重量，它就会先去调 `get_order`。"},
                    {"target": "指令里给清晰的工作指引", "text": "`instructions` 里写明“先用 get_order 查订单，必要时再用 estimate_shipping 估运费”，能显著降低小模型漏调第二步的概率。"},
                    {"target": "自动多轮工具循环无需手写 while", "text": "PydanticAI 内部会自动处理“调第 1 个工具 → 把结果喂回模型 → 模型再调第 2 个工具 → 最终生成中文总结”的全套循环。"},
                ],
                "modify": [
                    {"change": "查不到订单号时让工具给出明确提示", "how": "在 `get_order` 里查无此单时返回 `'未找到该订单号，请提醒用户核对'`，防止模型编造不存在的订单。"},
                    {"change": "限制单次问答最多调用工具的轮数", "how": "运行时传入 `usage_limits=UsageLimits(request_limit=6)` 避免模型陷入反复查工具的死循环。"},
                ],
                "limits": "参数量较小的本地模型有时只调用第一个工具就急着回答、漏掉第二个工具；生产场景建议选用工具调用能力较强的模型，或在指令中明确要求给出具体计算项。",
            },
            "stream-text-chunks": {
                "title": "流式输出回答（run_stream_sync）：边生成边打印，同时收集完整全文",
                "goal": "如果模型生成一段 300 字的回答需要 5 秒，用普通 `run_sync` 用户要盯着空白屏幕干等 5 秒。改用 `run_stream_sync` 搭配 `stream_text(delta=True)`，模型每吐出几个字就立刻刷到屏幕上，体验丝滑得多。",
                "result_summary": "终端实时逐字打印回答正文，结束后统计总文本块数（chunks）并确认拼接出的全文完整无缺。",
                "explain": [
                    {"target": "with agent.run_stream_sync(...) as response:", "text": "用上下文管理器开启一条流式响应通道，离开 `with` 块时自动释放底层 HTTP 连接。"},
                    {"target": "response.stream_text(delta=True) 增量吐字", "text": "`delta=True` 表示每次循环只拿到“新多出来的那几个字”，配合 `print(text, end='', flush=True)` 就能做出打字机效果；如果不加 `delta=True`，每次拿到的则是从头累积到当前的全文。"},
                    {"target": "顺手用 chunks.append(text) 留底存档", "text": "在实时打印给用户看的同时把每段增量存进列表，循环结束用 `''.join(chunks)` 拼出完整文本，方便入库或做日志记录。"},
                ],
                "modify": [
                    {"change": "在异步 FastAPI 项目里使用异步流式输出", "how": "改用 `async with agent.run_stream(...) as response:` 和 `async for text in response.stream_text(delta=True):`。"},
                    {"change": "流式结束后顺便打印本次 Token 消耗", "how": "在 `with` 块末尾调用 `print(response.usage())`。"},
                ],
                "limits": "如果 Agent 先调用了工具再输出最终文本，流式输出会在工具阶段先静默等待，直到进入最终回复阶段才开始吐字；具体事件流行为可配合 `agent.iter()` 细粒度监听。",
            },
            "structured-ticket-extract": {
                "title": "把一段杂乱的客服投诉，强制提取成带字段校验的 Pydantic 工单对象",
                "goal": "以前让大模型输出 JSON，动不动就多包一层 Markdown 代码块、拼错字段名，或者把 `priority` 填成系统不认识的词。在 PydanticAI 里只要设好 `output_type=SupportTicket`，框架会自动校验返回结果——不合法还会自动让模型重改，直到给你一个 100% 合规的 Python 对象。",
                "result_summary": "把非结构化客服文本精准提取成包含 `category`、`priority`、`summary`、`order_id` 的 `SupportTicket` JSON。",
                "explain": [
                    {"target": "class SupportTicket(BaseModel) 定义工单蓝图", "text": "用 `Literal['low', 'medium', 'high']` 把优先级死死锁在三个合法选项里，用 `Field(description=...)` 告诉模型每个字段该填什么。"},
                    {"target": "Agent(..., output_type=SupportTicket)", "text": "PydanticAI 会把模型类的 JSON Schema 交给大模型约束输出；拿回数据后自动跑 Pydantic 校验，任何类型不对或漏字段都会触发自动纠错重试。"},
                    {"target": "result.output 直接就是 SupportTicket 实例", "text": "不用自己写 `json.loads()`，直接 `result.output.priority` 点属性取值，编辑器还有完整自动补全和类型检查。"},
                ],
                "modify": [
                    {"change": "给工单加上自定义业务校验（比如订单号必须以 `ORD-` 开头）", "how": "在 `SupportTicket` 里用 Pydantic 的 `@field_validator('order_id')` 校验格式，不满足就抛 `ValueError`，PydanticAI 会把报错喂回模型让它修正。"},
                    {"change": "控制校验失败时最多自动重试几次", "how": "在 `Agent(..., retries=3)` 里调整最大重试次数。"},
                ],
                "limits": "结构化校验能保证“字段形状和枚举值合法”，但不能保证模型“业务判断一定准确”（比如把高优紧急故障误判为 medium）；此外 `TestModel` 模式下生成的字段值只是占位符，不代表真实语义提取效果。",
            },
            "system-prompt-dynamic": {
                "title": "用动态 @agent.system_prompt 实时把顾客姓名和当天星期注入提示词",
                "goal": "写死的静态提示词没法随用户和时间变化（比如“称呼当前登录的顾客小明”、“今天是周五”）。PydanticAI 允许你用 `@agent.system_prompt` 装饰器写小函数，在每次请求运行时动态读取 `ctx.deps` 和系统日期，拼出千人千面的系统提示词。",
                "result_summary": "回复中自然称呼传入的顾客名字，并结合动态注入的星期信息给出贴合语境的回应。",
                "explain": [
                    {"target": "静态 system_prompt + 动态 @agent.system_prompt 叠加", "text": "固定不变的语气规则写在 `Agent(..., system_prompt=...)` 里，随每次请求变化的信息交给装饰器函数动态生成，两者会自动拼在一起发给模型。"},
                    {"target": "从 ctx.deps 动态读取顾客称呼", "text": "`add_customer_name(ctx: RunContext[str])` 每次运行时才取值，所以同一个 `agent` 对象可以同时服务成千上万个不同名字的顾客。"},
                    {"target": "可以挂多个动态提示词函数按需组合", "text": "把“用户称呼”和“当前星期几”拆成两个独立小函数，各自只管一件事，比拼一长串 f-string 模板更好维护。"},
                ],
                "modify": [
                    {"change": "把固定的“周五”改成真实系统当前日期", "how": "导入 `from datetime import date`，在装饰器函数里返回 `f'今天是 {date.today().isoformat()}'`。"},
                    {"change": "让动态指令只在当前这次请求生效、不写进永久聊天历史", "how": "把 `@agent.system_prompt` 换成 `@agent.instructions`（PydanticAI 推荐的新写法，多 Agent 续聊时更干净）。"},
                ],
                "limits": "`@agent.system_prompt` 生成的内容会被保存进 `all_messages()` 对话历史里；如果同一段对话跨天继续或切换给另一个 Agent，旧的动态日期仍会留在历史记录中，此时更适合用 `@agent.instructions`。",
            },
            "testmodel-local-smoke": {
                "title": "用 TestModel + 禁用真实联网，零费用在本地跑通 Agent 与工具单元测试",
                "goal": "每次改完代码跑测试都去调真实大模型，既慢又花钱，结果还每次随机不一样。PydanticAI 内置了 `TestModel`，配合全局开关 `models.ALLOW_MODEL_REQUESTS = False`，能确保测试过程绝对不发真实网络请求，毫秒级验证工具注册和主流程是否畅通。",
                "result_summary": "在彻底禁止真实模型联网的前提下，成功触发 `echo_upper` 工具并返回预设输出文本。",
                "explain": [
                    {"target": "models.ALLOW_MODEL_REQUESTS = False（防误花钱保险丝）", "text": "打开这把锁之后，只要测试代码里不小心漏替换了某个真实模型，程序会立刻报错拦截，绝不会在 CI 流水线里偷偷烧 API 费用。"},
                    {"target": "TestModel(custom_output_text=...)", "text": "一个纯本地运行的假模型：它会自动按工具的 Schema 生成合法测试参数去真正调用你的 `@agent.tool` 函数，然后返回你指定的固定回复，结果 100% 可复现。"},
                    {"target": "适合放进 pytest 自动化测试套件", "text": "用来回归测试“工具函数有没有写错参数、依赖注入通不通、路由逻辑有没有崩”，跑完几十个用例不到 1 秒。"},
                ],
                "modify": [
                    {"change": "在 pytest 里临时替换已定义好的生产 Agent 的模型", "how": "使用 `with agent.override(model=TestModel()): result = agent.run_sync(...)`，不用改动生产代码里的 Agent 定义。"},
                    {"change": "验证某个特定工具确实被调用过", "how": "检查 `result.all_messages()` 里是否包含 `ToolCallPart(tool_name='echo_upper', ...)`。"},
                ],
                "limits": "`TestModel` 只验证“代码链路、Schema 形状和工具能否跑通”，完全不具备真实语言理解能力，无法用来评估提示词效果或回答质量（质量评估需结合真实模型抽测）。",
            },
            "tool-weather-agent": {
                "title": "用 @agent.tool 把查天气函数变成 AI 工具，让模型自主决定何时调用",
                "goal": "大模型自己不知道今天深圳下不下雨。只要给普通的 Python 查表/接口函数加上 `@agent.tool`，模型看到用户问天气时，就会自动停下来调你的函数拿到真实天气，再用自然流畅的中文汇报给用户。",
                "result_summary": "模型调用 `get_weather` 查出深圳小雨 24°C 的数据，并整理成一句自然中文汇报。",
                "explain": [
                    {"target": "@agent.tool 自动生成工具说明书", "text": "PydanticAI 会自动解析函数的参数名、类型（`city: str`）和 docstring，打包成工具描述发给模型，你不用手写冗长的 JSON Schema。"},
                    {"target": "函数首参 ctx: RunContext[None]", "text": "`@agent.tool` 装饰的函数固定把 `ctx` 放在第一位（哪怕暂时不用依赖也写 `RunContext[None]`）；如果确定完全不需要上下文，也可以换用 `@agent.tool_plain` 省掉 `ctx` 参数。"},
                    {"target": "把查不到的城市兜底写清楚", "text": "当用户问了字典里没有的城市时，工具返回一个明确提示字符串，模型就能如实告诉用户“暂不支持该城市”，而不是胡编温度。"},
                ],
                "modify": [
                    {"change": "省掉用不到的 `ctx` 参数让工具函数更简洁", "how": "把装饰器 `@agent.tool` 改成 `@agent.tool_plain`，直接写 `def get_weather(city: str) -> str:`。"},
                    {"change": "把固定字典换成真实第三方天气 API", "how": "把函数改成 `async def get_weather(...)` 并在里面用 `httpx.AsyncClient` 请求真实天气接口。"},
                ],
                "limits": "本案例使用内置固定字典演示工具机制；如果换成参数很小的本地模型，偶尔会出现不调工具直接瞎猜天气的情况，可以通过强化 `instructions` 或换更强模型解决。",
            },
        },
    },
    "model-api/litellm": {
        "taxonomy": [
            {
                "id": "completion",
                "name": "一套代码调遍所有大模型（统一对话接口）",
                "description": "用完全相同的 OpenAI 风格 `litellm.completion` 接口发起普通对话或流式打字机输出，底层自由切换本地与云端模型。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["basic", "单次问答补全"],
                    ["stream", "实时流式输出"],
                ],
            },
            {
                "id": "routing",
                "name": "按模型名路由、故障自动切备胎与重试",
                "description": "通过 `厂商/模型名` 前缀指派后端，并配置主模型挂掉时自动切到备用模型（Fallback）以及瞬时故障自动重试。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["model-string", "用前缀路由指定厂商"],
                    ["fallback", "主模型失败自动切备用"],
                    ["retry", "瞬时报错自动重试（Router）"],
                ],
            },
            {
                "id": "cost",
                "name": "Token 统计与调用费用估算",
                "description": "在发请求前估算消息消耗的 Token 数，并在价目表支持时算出本次对话花费的美元成本。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["tokens", "Token 计数与费用估算"],
                ],
            },
            {
                "id": "proxy",
                "name": "对接任意 OpenAI 兼容接口",
                "description": "用 `openai/` 前缀加上自定义 `api_base`，把本机 Ollama、vLLM 或私有网关统一纳入 LiteLLM 调用。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["openai-style", "自定义兼容接口地址"],
                ],
            },
            {
                "id": "common",
                "name": "环境探测与默认后端选择",
                "description": "启动前自动探测本机 Ollama 或云端密钥是否就绪，决定默认走哪条模型线路。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["setup", "自动探测可用后端"],
                ],
            },
        ],
        "cases": {
            "backend-env-resolve": {
                "title": "启动前自动探测可用后端：优先连本机 Ollama，否则回退云端配置",
                "goal": "同一份脚本既想在自己笔记本上零费用连本机 Ollama 跑，又想在没装 Ollama 的云服务器上读环境变量调云端 API。本案例展示如何先探测环境并打印最终选定的模型与参数，避免跑了一半才报连接失败。",
                "result_summary": "打印本机 Ollama 连通状态、解析出的默认模型路由串及生效参数，确认后端就绪。",
                "explain": [
                    {"target": "先探测再发请求（Fail-Fast 原则）", "text": "在真正进入业务逻辑前先跑一遍 `ollama_up()` 和 `default_model()`，把实际命中的模型名和地址打印出来，出问题一眼就能分清是配置错还是接口挂了。"},
                    {"target": "优先读取显式环境变量 LITELLM_MODEL", "text": "用户如果手动指定了模型就听用户的；没指定时自动检测本机 Ollama，再兜底到 OpenAI 配置，兼顾灵活性和开箱即用。"},
                    {"target": "敏感字段脱敏后再打印", "text": "打印生效参数时注意不要把 `api_key` 明文打进终端或日志里，避免无意间泄露密钥。"},
                ],
                "modify": [
                    {"change": "强制本次运行改走 Claude 或 Gemini 云端模型", "how": "在终端运行前设置环境变量 `export LITELLM_MODEL=anthropic/claude-3-5-haiku-latest`（并配好对应厂商 API Key）。"},
                    {"change": "同时探测多个候选后端并按优先级打分", "how": "在辅助函数里依次检查 `OLLAMA`、`OPENAI_API_KEY`、`ANTHROPIC_API_KEY`，谁可用就返回谁。"},
                ],
                "limits": "如果本机 Ollama 没启动、云端 API Key 也没配置，探测函数应当直接明确报错并告诉用户缺哪项配置，而不是继续往后执行抛出晦涩的网络超时。",
            },
            "cost-token-helpers": {
                "title": "用 token_counter 提前算 Token 数量，并用 completion_cost 估算花费",
                "goal": "调云端大模型按 Token 计费，超长文本还可能触发上下文长度报错。LiteLLM 内置了跨厂商的 `token_counter`（发请求前就能估字数开销）和 `completion_cost`（请求完直接算美元花费，本地免费模型无价目时优雅跳过）。",
                "result_summary": "打印输入消息的估算 Token 数，发起一次简短对话后尝试计算美元成本（本地 Ollama 模型诚实跳过计费）。",
                "explain": [
                    {"target": "litellm.token_counter(model=..., messages=...)", "text": "不用发真实网络请求就能把整段对话历史折算成 Token 数，适合在发送前检查“会不会超过模型上下文上限”或做预算预警。"},
                    {"target": "litellm.completion_cost(completion_response=r)", "text": "根据返回体里的 `usage`（输入/输出 Token 数）对照 LiteLLM 内置的各家云端价目表，直接算出这通对话花了几美分。"},
                    {"target": "本地模型无价目表时捕获异常优雅降级", "text": "像本机 Ollama 这类免费自托管模型不在美元价目表里，直接调 `completion_cost` 会报错；用 `try/except` 接住并记为 `0` 或 `N/A` 才是稳妥写法。"},
                ],
                "modify": [
                    {"change": "直接算一段纯文本（而非 messages 列表）占多少 Token", "how": "把 `messages=...` 换成 `text='你要估算的一段中文文本'`。"},
                    {"change": "给自建私有模型自定义每百万 Token 内部核算单价", "how": "调用 `litellm.completion_cost(..., custom_cost_per_token=...)` 或在初始化时通过 `litellm.register_model(...)` 注册自定义价格表。"},
                ],
                "limits": "不同厂商的分词器细节有差异，`token_counter` 对非 OpenAI 模型有时会回退到近似分词器估算，结果会有几个百分点误差；真实扣费以厂商账单与返回体的 `response.usage` 为准。",
            },
            "fallbacks-on-failure": {
                "title": "配置备用模型（Fallbacks）：主模型挂掉或限流时自动无缝切备胎",
                "goal": "线上调单一模型服务最怕遇到对方临时宕机、配额用光或模型名下线。LiteLLM 允许你在调用时直接传一个 `fallbacks=[...]` 备胎列表：主模型一报错，它会自动用同一份消息无缝重试备用模型，用户几乎无感知。",
                "result_summary": "主模型故意填了一个不存在的假名字，LiteLLM 检测到失败后自动切到本机可用 Ollama 模型并返回 `fallback-ok`。",
                "explain": [
                    {"target": "主模型故意写错（bad）验证容错真的生效", "text": "把 `model` 设成一个肯定报错的 `ollama/this-model-does-not-exist-xyz`，能亲眼确认故障切换逻辑确实跑通了，而不是摆设。"},
                    {"target": "fallbacks=[good] 自动接管", "text": "当主模型抛出连接错误、限流（429）或模型不存在错误时，LiteLLM 会按顺序把同样的 `messages` 自动发给列表里的下一个备用模型。"},
                    {"target": "跨厂商灾备（如 OpenAI → Anthropic → 本地模型）", "text": "因为 LiteLLM 统一了所有厂商的输入输出格式，主模型和备用模型完全可以是不同公司的模型，业务层拿到手的依然是同一个 OpenAI 风格响应体。"},
                ],
                "modify": [
                    {"change": "配置两级云端+本地三层灾备", "how": "把列表扩成 `fallbacks=['anthropic/claude-3-5-haiku-latest', 'ollama/qwen2.5:7b']`。"},
                    {"change": "在大型服务里集中管理全局 Fallback 策略", "how": "改用 `litellm.Router(..., fallbacks=[{'primary': ['backup1', 'backup2']}])`，这样业务代码只需传别名 `'primary'`。"},
                ],
                "limits": "不同版本的 LiteLLM 对 `completion(..., fallbacks=...)` 和 `Router` 的参数细节略有差异；另外切到备用模型后会增加总延迟，建议同时配合合理的单次 `timeout` 上限。",
            },
            "model-routing-string": {
                "title": "看懂“厂商/模型名”路由字符串（如 ollama/qwen），一行切换不同大模型",
                "goal": "为什么 LiteLLM 能用同一个 `completion()` 函数调 OpenAI、Claude、Gemini、Ollama 上百种模型？秘密全在 `model='厂商前缀/模型名'` 这串路由字符串里。本案例演示显式用 `ollama/<模型>` 加上 `api_base` 直连本机 Ollama。",
                "result_summary": "打印生效的路由字符串 `ollama/<model>` 和本机地址，并成功拿到本机模型回复。",
                "explain": [
                    {"target": "provider/model 路由语法", "text": "斜杠前面的 `ollama/` 告诉 LiteLLM“走 Ollama 的协议适配器”，斜杠后面才是真正传给 Ollama 服务的模型名字；同理还有 `anthropic/claude-...`、`gemini/gemini-...`。"},
                    {"target": "api_base=OLLAMA 指定本地地址", "text": "默认指向本机 `http://localhost:11434`，如果 Ollama 跑在局域网另一台带显卡的机器上，改这个 `api_base` 就能远程调用。"},
                    {"target": "零 SDK 绑定（一套代码吃遍百家）", "text": "不用为每家厂商分别装 SDK、学不同的参数名和返回结构，切换模型往往只需要改配置文件里的一行字符串。"},
                ],
                "modify": [
                    {"change": "一键切到 Google Gemini 或 Anthropic Claude", "how": "配好对应环境变量后，只需把 `model` 改成 `'gemini/gemini-2.5-flash'` 或 `'anthropic/claude-3-5-sonnet-latest'`（同时去掉本地 `api_base`）。"},
                    {"change": "连 Ollama 的 `/api/chat` 对话端点而不是旧补全端点", "how": "把前缀写成 `ollama_chat/<模型名>`，在多轮对话和工具调用场景下表现通常更贴合现代对话模板。"},
                ],
                "limits": "厂商前缀必须严格按照 LiteLLM 文档拼写（例如写错成 `local/` 会直接报错不认识）；此外不同厂商对冷门高级参数的支持程度不一，跨厂商切换时可传 `drop_params=True` 自动忽略不支持的参数。",
            },
            "openai-compatible-style": {
                "title": "用 openai/ 前缀 + 自定义 api_base，统一调用任意 OpenAI 兼容接口",
                "goal": "市面上很多私有部署的推理引擎（vLLM、SGLang、LM Studio、Ollama 的 `/v1` 接口或公司内部网关）都长得和 OpenAI API 一模一样，但模型名字是自定义的。只需在模型名前加 `openai/` 并填上 `api_base`，LiteLLM 就能直接按 OpenAI 协议去连它。",
                "result_summary": "通过 `openai/<model>` + 本机 `/v1` 兼容地址顺利连上 Ollama 并返回 `compat-ok`。",
                "explain": [
                    {"target": "model=f'openai/{CHAT}' 强制走 OpenAI 协议", "text": "加 `openai/` 前缀不是说真要去连 OpenAI 官网，而是告诉 LiteLLM：“按标准 OpenAI Chat Completions 协议打包请求，但把模型名原样发给我指定的服务器”。"},
                    {"target": "api_base=f'{OLLAMA}/v1' 注意末尾的 /v1", "text": "OpenAI 兼容接口通常挂在 `/v1` 路径下，少写 `/v1` 经常会报 404 找不到路径。"},
                    {"target": "api_key 占位符不可省略", "text": "虽然本机 Ollama 根本不校验密钥，但 OpenAI 协议客户端要求必须传一个非空 `api_key`（如 `'ollama'`），否则本地校验就会提前报错。"},
                ],
                "modify": [
                    {"change": "对接公司自建的 vLLM 或第三方中转站", "how": "把 `api_base` 换成 `https://你的域名/v1`，把 `api_key` 换成对方分配的真实令牌，再把 `CHAT` 换成服务暴露的模型 ID。"},
                    {"change": "在请求里附加自定义 HTTP 请求头（如网关鉴权头）", "how": "传入 `extra_headers={'X-Team-Id': 'ai-lab'}`。"},
                ],
                "limits": "本案例是在 Python 代码里直接调用 LiteLLM 库来访问兼容端口；如果你需要把 LiteLLM 本身部署成一个独立 HTTP 代理网关给非 Python 语言用，那是另一个独立的 `litellm --config` Proxy 服务形态。",
            },
            "retries-num-retries": {
                "title": "用 litellm.Router 配好别名与自动重试（num_retries），扛住网络抖动",
                "goal": "调用远程大模型接口时，偶尔碰上网络闪断、网关 502 或短暂限流非常正常。与其自己在业务代码里到处写 `for i in range(3): try...`，不如交给 `litellm.Router`：统一给模型起个逻辑别名，并配置 `num_retries=2` 自动帮你在后台静默重试。",
                "result_summary": "通过 `Router` 调用逻辑别名 `local-chat`（配置重试次数 2），成功拿到非空回复。",
                "explain": [
                    {"target": "model_name='local-chat'（逻辑别名解耦）", "text": "业务代码里只写逻辑名字 `'local-chat'`，以后底层想从本地 Ollama 换成云端大模型，或者挂 3 台机器做负载均衡，只需要改 `model_list` 配置，业务代码一行不动。"},
                    {"target": "num_retries=2（瞬时故障自动重试）", "text": "遇到可恢复的超时、连接重置或限流报错时，`Router` 会自动按退避策略重试最多 2 次，大大降低偶发报错率。"},
                    {"target": "适合中大型项目的统一调用入口", "text": "相比散落在各处的裸 `litellm.completion(...)`，把配置收拢到一个全局 `Router` 对象里，同时支持重试、限流、多 Key 轮询和自动切备用。"},
                ],
                "modify": [
                    {"change": "给同一个别名 `'local-chat'` 挂两台机器做负载均衡", "how": "在 `model_list` 里放两条 `model_name` 都是 `'local-chat'`、但 `api_base` 指向不同机器的配置，`Router` 会自动分摊流量。"},
                    {"change": "同时限制每次请求超时时间避免重试等太久", "how": "在 `Router(..., num_retries=2, timeout=15)` 里加上单次超时秒数。"},
                ],
                "limits": "本案例在健康本机后端上演示配置方式，没有故意制造网络故障；注意自动重试不适合对“确定性参数错误（400）”盲目重发，且总耗时在最坏情况下会是单次超时的数倍。",
            },
            "stream-completion": {
                "title": "开启 stream=True 流式输出：边收边打印，不用干等整段回答生成完",
                "goal": "让用户盯着空白界面等 10 秒再一次性弹出整段答案体验很差。在 `litellm.completion` 里加上 `stream=True`，返回值就变成一个迭代器，模型每吐出几个字你就能立刻打印出来，最后再把碎片拼回完整文本。",
                "result_summary": "终端实时流式打印出一句 20 字以内的中文短句，并成功汇总成完整字符串。",
                "explain": [
                    {"target": "stream=True 返回逐块迭代器", "text": "开启后 `completion` 不会阻塞等整句生成完，而是立刻返回一个流式迭代器，让你逐个取出每个 `chunk`。"},
                    {"target": "delta = chunk.choices[0].delta.content", "text": "每一小块新增文字藏在 `delta.content` 里；因为部分厂商首尾心跳包或角色包里的 `content` 可能是 `None` 或空串，取出前一定要判空过滤。"},
                    {"target": "print(delta, end='', flush=True) 立刻刷屏", "text": "`end=''` 防止每吐两个字就换行，`flush=True` 强制立刻冲出缓冲区显示在终端上，配合 `parts.append(delta)` 同步留存全文。"},
                ],
                "modify": [
                    {"change": "在异步服务里用异步流式接口不阻塞其他请求", "how": "把 `litellm.completion(..., stream=True)` 换成 `await litellm.acompletion(..., stream=True)`，循环改成 `async for chunk in stream:`。"},
                    {"change": "顺便在流式结束时拿到本次对话的 Token 用量", "how": "传入 `stream_options={'include_usage': True}`（支持的厂商会在最后一个 chunk 里带上 `usage` 字段）。"},
                ],
                "limits": "不同厂商流式包的末尾结构略有差异，代码里读取 `chunk.choices` 和 `delta.content` 时务必做好空列表/空值防护；另外流式输出开启后，部分中间件缓存或自动校验会更难介入。",
            },
            "unified-completion": {
                "title": "用 litellm.completion 发起最简一次对话并取出助手回复",
                "goal": "这是使用 LiteLLM 的最小起点：不管底层连的是本机 Ollama 还是云端 OpenAI/Claude/Gemini，只要按标准的 `messages=[{'role': 'user', 'content': '...'}]` 格式传给 `litellm.completion`，就能从统一的 `choices[0].message.content` 里拿到回复文本。",
                "result_summary": "打印当前生效模型名，并收到助手对 `1+1=?` 的简短中文回复。",
                "explain": [
                    {"target": "messages 列表采用统一 OpenAI 对话格式", "text": "每条消息都是 `{'role': 'system'|'user'|'assistant', 'content': '...'}`；LiteLLM 会在底层自动把它翻译成目标厂商（如 Anthropic 或 Gemini）各自的专属格式。"},
                    {"target": "r.choices[0].message.content or ''", "text": "所有厂商的返回值都会被 LiteLLM 归一化成标准的 OpenAI 响应对象，所以取文本的写法永远不变；加上 `or ''` 防止偶发 `None` 导致后续字符串操作报错。"},
                    {"target": "通过 **kw 传入环境适配参数", "text": "比如连接本地思考模型（如 Qwen3 / DeepSeek-R1）时，可以在额外参数里关掉冗长的思考过程，让简单问答更快更直接。"},
                ],
                "modify": [
                    {"change": "加上一条系统提示词设定助手角色", "how": "把 `messages` 改成 `[{'role': 'system', 'content': '你是简洁的技术助教'}, {'role': 'user', 'content': '1+1=?'}]`。"},
                    {"change": "限制最大回复长度并降低随机性", "how": "在 `litellm.completion(...)` 中加上 `max_tokens=64, temperature=0.2`。"},
                ],
                "limits": "带内置深度思考链的本地模型在 Ollama 下如果没传 `extra_body={'think': False}`，哪怕回答 `1+1=?` 也可能先输出一大段思考过程拖慢速度。",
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

# 独立质量审查：stdlib

- 日期：2026-12-15
- 根目录：`Gallery_Taxonomy/stdlib/`
- 包：asyncio, concurrent.futures, contextlib, dataclasses, json, logging, multiprocessing, pathlib, sqlite3, subprocess, threading, typing
- 方法：结构盘点、case/example/log/VERIFY 交叉核对、API 覆盖启发式、抽查实跑（asyncio/logging/contextlib/multiprocessing/subprocess）、对照 `project-list.md` LLM 工程定位
- 约束：本轮只出报告，不大规模改代码

## 总评

结构完整、案例可独立运行、VERIFY/`verify_run` 与抽查实跑一致，**未发现把未跑通冒充 `local` 的造假**。主要短板是：**全主题 `result.sample` 换行被写成字面 `\n`（展示损坏）**，以及 **若干包案例偏语言教材、LLM/Agent 场景锚点弱**。

| 检查项 | 结论 |
| --- | --- |
| 结构 | 通过：12 包均有 content/examples/reports/site/scripts；case≈example≈log 对齐 |
| 案例独立 | 通过：无跨 example import；fixtures 多为脚本内自建 |
| 验证诚实 | 基本通过：全部 `verification.status=local`，verify_run 全绿；logging 部分案例断言偏弱 |
| description | meta / `prepare_pages.DESCRIPTIONS` 齐全；**本地 bundle.json 缺 `description` 字段**（发布时由 prepare_pages 注入） |
| 基础入口 | 基本通过：各包均有 `level=basic`；subprocess 缺 `Popen` 略缺口 |
| LLM 工程相关性 | 参差：asyncio/json/logging/typing/pathlib/subprocess/sqlite3 较好；dataclasses/contextlib/threading/multiprocessing 偏弱 |
| 代码抽查 | 实跑通过；multiprocessing 有 `if __name__` 守卫；未见 shell=True 误示范 |

## 严重问题

1. **全主题 `result.sample` 换行转义错误（109/109）**  
   JSON 里存的是字面量 `\n` 两字符，不是真实换行。站点 `<pre class="result-sample">` 会显示成单行带 `\n`。对比 `data-validation/pydantic`、`api-serving/fastapi` 等同结构案例使用真实换行。影响全部 stdlib 包的结果预览可信度与观感。

2. **LLM 工程相关性不足（主题定位偏差）**  
   `project-list.md` 将 stdlib 定位为「大模型工程中值得掌握」。下列包案例 goal/title 几乎是纯语言 API 教程，缺少配置/消息/工具/并发扇出等工程锚点：  
   - **dataclasses**、**contextlib**：几乎无 Agent/LLM 语境  
   - **threading**、**multiprocessing**：通用并发教材，未挂到阻塞 SDK / CPU 预处理 / worker 等场景  
   - **concurrent.futures**：meta 写「并行下载」，案例也偏通用，LLM 关联弱于 asyncio  

其余问题见「中等问题」，不升格为严重。

## 中等问题

1. **本地 `bundle.json` 无 `description`**：各包 `scripts/build_content.py` 未写入该字段；`meta.json` 有文案且与 `prepare_pages.DESCRIPTIONS` 一致。共享 Pages viewer 依赖发布注入；本地包站 hero 本身写死通用 lede，不读 description。  
2. **logging 若干基础案例缺 assert**：如 `basic_config_console` goal 称 debug 不可见，脚本只打 INFO 后 `PASS`，未断言级别过滤。仍属真实跑通，但验收偏松。  
3. **contextlib `suppress_exceptions` 无 assert**：能跑，语义证明弱。  
4. **subprocess 基础入口缺 `Popen`**：`run`/`check_output`/`input=` 覆盖主路径，长生命周期工具进程模式未建案例。  
5. **typing 未演示 `Optional`/`cast`**：已用 `X | None` 与 Protocol/TypedDict 等，缺口较小。

## 逐包一句话

| 包 | 一句话 |
| --- | --- |
| asyncio | 10 案结构扎实、扇出/限流/超时/流式 chunk 贴 LLM，验证全 local；受 sample `\n` 通病影响。 |
| concurrent.futures | 线程池+进程池与 Future API 覆盖全，独立可跑；LLM 场景锚点弱于 asyncio，偏通用并行教材。 |
| contextlib | 9 个 basic 覆盖 contextmanager/ExitStack/suppress 等入口完整，但几乎无 LLM/资源治理叙事。 |
| dataclasses | 语言特性覆盖好（frozen/replace/post_init 等），缺「配置/工具参数/消息结构」工程化案例包装。 |
| json | loads/dumps/JSONL/自定义编解码贴近模型 I/O；fixtures 自写自读，独立性和验证诚实良好。 |
| logging | Agent 向结构化日志方向对，VERIFY 诚实；多个案例无 assert，basicConfig 对「debug 不可见」验收偏松。 |
| multiprocessing | Process/Pool/IPC/共享内存齐全且有 `__main__` 守卫，验证可信；场景偏通用 CPU，LLM 关联弱。 |
| pathlib | 语料/配置/临时工作区路径操作清楚，含 path jail；与数据集/权重管理叙事匹配。 |
| sqlite3 | CRUD/事务/参数化/Row 基础入口完整，`:memory:` 友好；Agent 记忆定位在 meta，案例偏标准 SQL 教程。 |
| subprocess | 安全 argv、超时、env、stdin 工具调用路径正确且无 shell=True；缺 Popen 长进程入口。 |
| threading | Lock/Event/Barrier/Semaphore/local/Timer 基础面全，验证通过；缺与阻塞模型 SDK 的工程挂钩。 |
| typing | Protocol/TypedDict/Literal/Annotated/Callable 明显服务工具与 LLM client；Optional/cast 未单独示范。 |

## 抽查证据（节选）

- 实跑：`gather_llm_fanout.py`、`basic_config_console.py`、`suppress_exceptions.py`、`process_pool_map.py`、`list_args_no_shell.py` → 退出码 0 且含 PASS。  
- `verify_run.json`：各包 passed==total（asyncio 10/10，其余 9/9）。  
- sample 转义：stdlib 109 案均为字面 `\n`；对照 pydantic/fastapi 为真实换行。  
- 端口：4401–4412 无冲突。

## 建议（不在本轮实施）

1. 批量把 `content/cases/*.json` 的 `result.sample` 改为真实多行字符串，并重建 bundle。  
2. 为 dataclasses/contextlib/threading/multiprocessing（及 concurrent.futures）补 1–2 个带 Agent/LLM 语境的案例包装（不必换 API）。  
3. logging 基础案补最小 assert；subprocess 可增一则 `Popen`+`communicate` 基础入口。  
4. 统一 build_content 写入 `description`，避免本地 bundle 与 meta 漂移。

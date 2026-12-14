# MCP Gallery — 交付报告

日期：2026-12-14

## 1. 网站

- 地址：http://127.0.0.1:4322/
- 启动：`npm run dev`（内部先跑 `scripts/build_content.py`）
- 路径：`Gallery_Taxonomy/agent-workflows/mcp`

## 2. 结构

| 路径 | 内容 |
|---|---|
| `content/taxonomy.json` | 6 域（server/client/transport/tools/resources + common） |
| `content/cases/` | **9** 个案例元数据 |
| `examples/` | 9 个主入口 + `_servers/` 辅助 Server |
| `site/` | Vite 站；首页 `h1` 用 `bundle.title`；badge 支持 local/external/mock/partial |
| `research/VERIFY.md` | 实跑证据 |
| `requirements.txt` | `mcp==2.3.0` |

## 3. 案例清单（9，全部 local）

| id | domain | 要点 |
|---|---|---|
| define-echo-tool | server/basics | MCPServer + 进程内 Client |
| stdio-echo-tool-server | transport/stdio | StdioServerParameters 子进程 |
| client-list-tools | client/discover | list_tools + inputSchema |
| client-call-tool | client/invoke | call_tool 文本/结构化结果 |
| define-resource-text | resources/read | 固定 URI + 模板 |
| multi-tool-calculator | tools/multi | 多工具连续调用 |
| prompt-template-server | server/compose | prompts + get_prompt |
| tool-error-handling | common/errors | ToolError → is_error |
| session-lifecycle | common/session | ClientSession 全生命周期 |

## 4. 验证

- Python 3.12 + `mcp==2.3.0`，9/9 EXIT 0
- `python3 scripts/build_content.py` → 9 cases, local=9
- **无需 LLM**（LOCAL_MODEL.md 标明 N/A）

## 5. 有意未覆盖（gaps）

- Streamable HTTP / SSE 部署与鉴权
- OAuth、elicitation、sampling、completions、subscriptions
- 低阶 `Server`（非 MCPServer）手写 handler
- 与 Claude Desktop / Cursor 等真实 Host 的配置联调（文档可指引，本库保持纯本地可跑）
- 进度上报、cancellation、OpenTelemetry

以上不阻塞「stdio + tools/resources/prompts + Client」核心操作空间。

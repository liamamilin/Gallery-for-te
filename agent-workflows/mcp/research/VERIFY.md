# MCP Gallery 实跑验证

日期：2026-12-14  
环境：`/opt/homebrew/bin/python3.12` + 项目 `.venv`，`mcp==2.3.0`  
命令：`.venv/bin/python examples/<id>.py`（全部 EXIT 0）

## 汇总

| Case id | 模式 | status | 关键输出摘要 |
|---|---|---|---|
| define-echo-tool | 进程内 Client(mcp) | local | echo: hello-mcp |
| stdio-echo-tool-server | stdio 子进程 | local | echo: 你好，MCP |
| client-list-tools | stdio | local | 4 工具 add/subtract/multiply/divide |
| client-call-tool | stdio | local | content 42.0 / structured result 42.0 |
| define-resource-text | 进程内 | local | doc://readme + notes/stdio |
| multi-tool-calculator | 进程内 | local | 5.0 / 30.0 / 5.0 |
| prompt-template-server | 进程内 | local | code_review user 消息渲染 |
| tool-error-handling | 进程内 | local | ToolError → is_error True |
| session-lifecycle | ClientSession+stdio | local | initialize→list→call→close |

## 锚点

### define-echo-tool
`capabilities tools: True` / `echo: hello-mcp`

### stdio-echo-tool-server
`server: EchoServer` / `echo: 你好，MCP`

### client-list-tools
`共 4 个工具` + inputSchema

### client-call-tool
`structured_content: {'result': 42.0}`

### define-resource-text
`resources: ['doc://readme']` / `templates: ['doc://notes/{topic}']`

### multi-tool-calculator
`2+3 = {'result': 5.0}` 等

### prompt-template-server
`message role=user: 请以资深工程师身份审查这段 Python 代码...`

### tool-error-handling
`bad is_error: True` / `Unknown tool: no_such_tool`

### session-lifecycle
`protocol: 2025-11-25` / `ping → pong` / `shout → MCP`

## API 口径（已对照安装包）

- `from mcp.server import MCPServer`（v2；无 `mcp.server.fastmcp.FastMCP`）
- `from mcp import Client, ClientSession, StdioServerParameters, stdio_client`
- 结果字段：`structured_content`、`is_error`、`server_info`、`protocol_version`、`input_schema`

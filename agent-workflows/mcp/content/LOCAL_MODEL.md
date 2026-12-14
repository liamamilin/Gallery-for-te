# 本地模型验证口径

本 Gallery 面向 **MCP Python SDK 本身**（Server / Client / 传输 / 工具与资源），**不需要任何 LLM**。

| 项 | 说明 |
|---|---|
| 云端 LLM | N/A |
| 本地 Ollama | N/A |
| 验证方式 | 进程内 `Client(mcp)` 或 stdio 子进程 `Client(StdioServerParameters(...))` 实跑 |

## 验证等级

- **local**：本机安装 `mcp` 后直接跑通，无外部 API。
- **external / mock / partial**：本库绝大多数案例应为 `local`；若引入需密钥的远端 MCP Host，再标 `external`。

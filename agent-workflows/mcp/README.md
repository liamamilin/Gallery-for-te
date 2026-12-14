# MCP Gallery

官方 **MCP Python SDK**（`mcp` v2）完整可运行中文操作案例库。按「想完成的事情」浏览：定义 Server、stdio 连接、list/call tools、读写 resources、prompts、错误处理与会话生命周期。

**不需要云端或本地 LLM**——Client 直接对话 Server。

## 启动网站

需要 Node.js 20+。端口 **4322**。

```bash
cd Gallery_Taxonomy/agent-workflows/mcp
npm --prefix site install   # 首次
npm run dev
```

浏览器：http://127.0.0.1:4322/

## 运行案例

```bash
/opt/homebrew/bin/python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python examples/define_echo_tool.py
python examples/stdio_echo_tool_server.py
# …其余见 content/cases/
```

## 目录

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/` | 案例元数据 |
| `examples/` | 完整可运行 Python |
| `examples/_servers/` | stdio 子进程 Server |
| `research/VERIFY.md` | 实跑记录 |
| `reports/DELIVERY.md` | 交付报告 |
| `site/` | Vite 静态站 |

## 验证口径

`verification.status=local`：本机安装 `mcp` 后实跑通过。无 LLM。详见 `content/LOCAL_MODEL.md`。

## SDK 注意

v2 将 FastMCP 更名为 **MCPServer**：`from mcp.server import MCPServer`。见 [Migration Guide](https://py.sdk.modelcontextprotocol.io/migration/)。

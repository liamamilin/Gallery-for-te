# 统一案例规范（MCP Gallery）

对齐 langchain Gallery 的 CASE_SPEC 字段；本库 TARGET 为官方 `mcp` Python SDK（v2）。

## 文件布局

```text
content/
  taxonomy.json
  versions.json
  refs.json
  cases/<id>.json
examples/<id_with_underscores>.py   # 主入口（build_content 必读）
examples/_servers/*.py              # stdio 子进程 Server（由主入口 spawn）
```

## cases/<id>.json 必填字段

| 字段 | 说明 |
|---|---|
| `id` | kebab-case，与文件名一致 |
| `domain` / `group` | 对应 taxonomy |
| `level` | `basic` \| `standard` \| `advanced` |
| `title` | 最终能实现什么（动词开头） |
| `goal` | 使用场景 |
| `result.summary` / `result.sample` | 运行后得到什么 |
| `setup.python` / `setup.install[]` / `setup.env[]` / `setup.files[]` | 环境 |
| `packages[]` | 依赖包名 |
| `run` | 运行命令 |
| `input` | 测试输入说明 |
| `explain[]` | `{target, text}` |
| `modify[]` | `{change, how}` |
| `limits` | 边界 |
| `refs[]` | refs.json 键 |
| `tags[]` | 搜索标签 |
| `kind` | 如「官方能力」 |
| `verification` | `{status, note}`：`local` \| `external` \| `mock` \| `partial` \| `unverified` |
| `related[]` | 相关案例 id |

## MCP 口径

- Server：`from mcp.server import MCPServer`（v2；v1 的 FastMCP 已更名）
- 高阶 Client：`from mcp import Client`（可接 `MCPServer` 进程内、或 `StdioServerParameters`）
- 低阶会话：`ClientSession` + `stdio_client`
- 全部案例默认 **本地可跑**，不依赖云端 LLM

# LangGraph Gallery

面向实际任务的 **LangGraph** 完整可运行中文案例库。按「想完成的事情」浏览：StateGraph、条件路由、并行/Send、Checkpoint、interrupt HITL、ToolNode、流式更新。

## 启动网站

需要 Node.js 20+。端口 **4321**。

```bash
cd Gallery_Taxonomy/agent-workflows/langgraph
npm --prefix site install   # 首次
python3 scripts/build_content.py
npm run dev
```

浏览器打开：http://127.0.0.1:4321/

## 运行案例

需要 Python 3.12+（推荐 `/opt/homebrew/bin/python3.12`）。多数案例为纯规则，无需模型。

```bash
/opt/homebrew/bin/python3.12 -m venv .venv312
source .venv312/bin/activate
pip install -r requirements.txt

python examples/basic_linear_graph.py
python examples/interrupt_approve_refund.py
# …
```

若运行依赖真实 LLM 的变体，使用本机 [Ollama](https://ollama.com/) OpenAI 兼容接口：

```bash
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx   # 可回退 qwen3.5:2b
```

本地模型约定见 `content/LOCAL_MODEL.md`。

## 目录

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/` | 案例元数据 |
| `examples/` | 完整可运行 Python |
| `research/` | 验证日志 |
| `reports/` | 交付报告 |
| `site/` | Vite 浏览网站 |

## 验证口径

- `local`：本机实跑通过（含纯规则）
- `mock`：确定性 Mock / 规则假模型（如 ToolNode 案例的决策节点）
- `external` / `partial` / `unverified`：见案例页说明

构建内容包：`python3 scripts/build_content.py` → `site/public/content/bundle.json`。

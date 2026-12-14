# LangChain Gallery V2

多 Agent 并行调研与建设的 LangChain / LangGraph **完整可运行**中文案例库。按「想完成的事情」浏览，复制独立实现，用本机模型跑通。

## 启动网站

需要 Node.js 20+。

```bash
cd Gallery_Taxonomy/agent-workflows/langchain
npm --prefix site install   # 首次
npm run dev
```

浏览器打开：http://127.0.0.1:4174/

## 运行案例

需要 Python 3.12+ 与本机 [Ollama](https://ollama.com/)（默认聊天模型 `qwen3.5:9b-mlx`）。

```bash
/opt/homebrew/bin/python3.12 -m venv .venv312
source .venv312/bin/activate
pip install -r requirements.txt

export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export OPENAI_MODEL=qwen3.5:9b-mlx
export OPENAI_EMBED_MODEL=bge-m3:latest

python examples/first_create_agent.py
```

本地模型约定见 `content/LOCAL_MODEL.md`。

## 目录

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/` | 案例元数据 |
| `examples/` | 完整可运行 Python |
| `fixtures/` | 样例数据 |
| `research/` | 六路调研与建设验证 |
| `reports/` | 整合与审查报告 |
| `site/` | 可浏览网站 |

## 验证口径

案例页的 verification：`local` = 本机（含 Ollama）实跑通过；不把 Mock 冒充真实模型结果。

# DSPy Gallery

面向「想完成的事情」组织的 **DSPy** 完整可运行中文案例库。复制独立脚本，用本机 Ollama 跑通后改成自己的程序。

## 启动网站

需要 Node.js 20+。端口 **4326**。

```bash
cd Gallery_Taxonomy/agent-workflows/dspy
npm --prefix site install   # 首次
npm run dev
```

浏览器打开：http://127.0.0.1:4326/

## 运行案例

需要 Python 3.12+、本机 [Ollama](https://ollama.com/)，默认模型 `qwen3.5:9b-mlx`。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
export DSPY_MODEL=qwen3.5:9b-mlx   # 失败可改 qwen3.5:2b

python examples/first_predict_qa.py
```

本地模型约定见 `content/LOCAL_MODEL.md`。

## 目录

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/` | 案例元数据 |
| `examples/` | 完整可运行 Python |
| `research/VERIFY.md` | API 与实跑证据 |
| `reports/DELIVERY.md` | 交付报告 |
| `site/` | 可浏览网站 |

## 验证口径

`local` = 本机 Ollama 实跑通过。DSPy 3.5 无 `Assert`/`Suggest`，约束案例使用 `Refine`。

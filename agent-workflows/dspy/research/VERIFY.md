# DSPy API 与案例验证（2026-12-14）

## 环境

- Python 3.12.14 + venv `.venv`
- 包：`dspy==3.5.0`（`pip install dspy`）
- LM：Ollama OpenAI-compat `http://127.0.0.1:11434/v1`
- 模型：`qwen3.5:9b-mlx`（回退候选 `qwen3.5:2b`）

## API 核对（安装包实测）

| 符号 | 状态 |
|---|---|
| `dspy.Predict` | 存在 |
| `dspy.ChainOfThought` | 存在 |
| `dspy.Signature` / `InputField` / `OutputField` | 存在 |
| `dspy.Module` | 存在 |
| `dspy.ReAct` | 存在；`tools: list[Callable\|Tool]`，`max_iters` |
| `dspy.LM` | 存在；`openai/<tag>` + `api_base`/`api_key` 可用 |
| `dspy.teleprompt.BootstrapFewShot` | 存在 |
| `dspy.Retrieve` | 存在（本库 RAG 案例用假检索，未依赖 ColBERT） |
| `dspy.Refine` / `dspy.BestOfN` | 存在 |
| `dspy.Assert` / `dspy.Suggest` | **不存在**（文档：2.6 起由 Refine/BestOfN 替代） |

### LM 冒烟

```python
lm = dspy.LM(
    "openai/qwen3.5:9b-mlx",
    api_base="http://127.0.0.1:11434/v1",
    api_key="ollama",
    model_type="chat",
)
dspy.configure(lm=lm)
```

`Predict("question -> answer")` 对「1+1等于几？」返回 `2`。

## 案例实跑

完整日志：`research/run_logs.txt`。全部 `EXIT:0`，状态均为 **local**。

### configure-ollama-lm

- reply: `就绪`

### first-predict-qa

- answer: `巴黎是法国的首都。`

### chain-of-thought-math

- answer: `33.4`（含 reasoning）

### custom-signature-fields

- category=`退款`，urgency=`高`

### module-pipeline

- intent=`shipping`，中文 reply 正常

### retrieve-then-answer

- 假检索命中 Ollama 配置文档；answer 引用 `dspy.LM(... api_key='ollama')`

### refine-constrained-output

- answer=`日本`，reward=`1.0`

### react-tool-agent

- answer: `机械键盘还有货，还剩3件。`

### bootstrap-fewshot-optimize

- Bootstrapped 2 full traces；测试 `sentiment: 正面`；`demos: 4`

## 说明

- 用户建议的 assert-or-suggest 案例落地为 `refine-constrained-output`（API 现实）。
- `retrieve-then-answer` 检索侧为演示假检索；生成侧为本机 LM，整体标 local。

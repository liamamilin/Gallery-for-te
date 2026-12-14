# 本地模型验证口径（DSPy）

本机 Ollama 可用模型（2026-12-14 实测）：

| 用途 | 模型 | 说明 |
|---|---|---|
| **默认聊天 / Predict / CoT / ReAct** | `qwen3.5:9b-mlx` | 本地 9B，端到端验证优先 |
| 轻量回退 | `qwen3.5:2b` | 更快，能力较弱 |

## DSPy 接入约定

```python
import dspy

lm = dspy.LM(
    "openai/qwen3.5:9b-mlx",
    api_base="http://127.0.0.1:11434/v1",
    api_key="ollama",
    model_type="chat",
)
dspy.configure(lm=lm)
```

可用环境变量覆盖：

```bash
export DSPY_MODEL=qwen3.5:9b-mlx          # 或 qwen3.5:2b
export OPENAI_API_BASE=http://127.0.0.1:11434/v1
export OPENAI_API_KEY=ollama
```

案例通过 `examples/_gallery_runtime.py` 的 `configure_lm()` 统一配置。

## 验证等级怎么标

- **local**：本机 Ollama 实跑通过并记录输出。
- **external**：需云端 API，本轮未端到端实测。
- **mock**：确定性假检索/假工具，不冒充模型推理。
- **partial**：代码完整，但优化过慢、不稳定或仅部分路径实测。

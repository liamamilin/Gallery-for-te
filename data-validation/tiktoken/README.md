# Tiktoken Gallery

按「用户想完成的事」组织的 [tiktoken](https://github.com/openai/tiktoken) 操作案例库：选编码、编解码、数 token、控预算、处理特殊 token、估算 chat prompt。共 13 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/data-validation/tiktoken
python3 -m venv .venv && source .venv/bin/activate   # Python >= 3.9
pip install -r requirements.txt
python examples/basic_encoding_for_model.py
```

每个案例都是单文件、互相独立。首次加载某个 encoding 需联网下载 BPE 文件；之后可读本地缓存（见 `offline_cache_dir.py`）。不需要 OpenAI API Key。

## 启动网站（端口 4203）

```bash
python3 scripts/build_content.py      # 生成 site/public/content/bundle.json
npm --prefix site install             # 首次
npm run dev                           # = build:content + vite，http://127.0.0.1:4203
```

生产预览：`npm run build && npm run preview`（同样 4203）。

## 目录

- `content/`：taxonomy.json、refs.json、versions.json、meta.json、cases/*.json
- `examples/`：案例代码，文件名为案例 id 的下划线形式（`-` → `_`）
- `research/`：TASKS.md（任务清单）、SOURCES.md（来源）
- `reports/VERIFY.md`：每个案例的验证状态、命令与输出；`reports/logs/` 为原始输出
- `scripts/build_content.py`：合并案例与代码为站点用 bundle

## 验证说明

案例在 Python 3.10.13 + tiktoken 0.14.0 上实测通过（exit 0）。chat 估算未与 API `usage` 对照；详见 `reports/VERIFY.md`。

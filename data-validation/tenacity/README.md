# Tenacity Gallery

按「用户想完成的事」组织的 [tenacity](https://github.com/jd/tenacity) 操作案例库：固定次数、指数退避、异常过滤、stop/wait/retry 组合、回调与 reraise、异步与代码块、本机 HTTP/LLM 抖动场景。共 **14** 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/data-validation/tenacity
python3 -m venv .venv && source .venv/bin/activate   # Python >= 3.10
pip install -r requirements.txt
python examples/fixed_attempts_basic.py
```

每个案例单文件、互相独立。HTTP 案例用标准库 `http.server` + `urllib` 走本机端口，不需外网；LLM 案例为本地 Fake 客户端（验证状态为 `mock`）。

批量验证：

```bash
python scripts/verify_examples.py   # 要求退出码 0 且末行 PASS
```

## 启动网站（端口 4204）

```bash
python3 scripts/build_content.py      # 生成 site/public/content/bundle.json
npm --prefix site install             # 首次
npm run dev                           # = build:content + vite，http://127.0.0.1:4204
```

生产预览：`npm run build && npm run preview`（同样 4204）。

## 目录

- `content/`：taxonomy.json、refs.json、versions.json、meta.json、cases/*.json
- `examples/`：案例代码，文件名为案例 id 的下划线形式
- `research/`：TASKS.md（任务清单）、SOURCES.md（来源）
- `reports/VERIFY.md`：每个案例的验证状态、命令与输出；`reports/logs/` 为原始输出
- `scripts/build_content.py`：合并案例与代码为站点用 bundle
- `scripts/verify_examples.py`：批量实跑 examples

## 验证说明

案例在 Python 3.10.13 + tenacity 9.2.1 上实测：14/14 退出码 0 且打印 `PASS`。其中 12 个 `local`，2 个 LLM 场景为 `mock`（Fake 客户端）。详见 `reports/VERIFY.md`。

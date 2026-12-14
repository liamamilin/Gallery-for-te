# JSON Schema Gallery

按「用户想完成的事」组织的 [jsonschema](https://github.com/python-jsonschema/jsonschema) 操作案例库：基础 validate、Draft Validator、FormatChecker、自定义 format、iter_errors、错误路径、check_schema、本地 `$ref`、常见失败形态、本地 LLM 工具参数校验。共 **10** 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/data-validation/jsonschema
python3 -m venv .venv && source .venv/bin/activate   # Python >= 3.10
pip install -r requirements.txt
python examples/validate_dict_basic.py
```

每个案例单文件、互相独立。LLM 案例为本地 Fake 工具参数（无外网、无真实 API）。

批量验证：

```bash
python scripts/verify_examples.py   # 要求退出码 0 且末行 PASS
```

## 启动网站（端口 4205）

```bash
python3 scripts/build_content.py      # 生成 site/public/content/bundle.json
npm --prefix site install             # 首次
npm run dev                           # = build:content + vite，http://127.0.0.1:4205
```

生产预览：`npm run build && npm run preview`（同样 4205）。

## 目录

- `content/`：taxonomy.json、refs.json、versions.json、meta.json、cases/*.json
- `examples/`：案例代码，文件名为案例 id 的下划线形式
- `research/`：TASKS.md（任务清单）、SOURCES.md（来源）
- `reports/VERIFY.md`：每个案例的验证状态、命令与输出；`reports/logs/` 为原始输出
- `scripts/build_content.py`：合并案例与代码为站点用 bundle
- `scripts/verify_examples.py`：批量实跑 examples

## 验证说明

案例在 Python 3.10.13 + jsonschema 4.26.0 上实测：**10/10** 退出码 0 且打印 `PASS`，全部为 `local`。详见 `reports/VERIFY.md`。

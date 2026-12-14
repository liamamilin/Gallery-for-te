# Pydantic Gallery

按「用户想完成的事」组织的 pydantic（数据结构定义、类型验证）操作案例库，共 14 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/data-validation/pydantic
python3 -m venv .venv && source .venv/bin/activate   # Python >= 3.11
pip install -r requirements.txt
python examples/basic_model_parse_dict_json.py
```

每个案例都是单文件、互相独立，无需 API Key 或网络。`settings_from_env.py` 需要 `pydantic-settings`（已在 requirements.txt）。

## 启动网站（端口 4201）

```bash
python3 scripts/build_content.py      # 生成 site/public/content/bundle.json
npm --prefix site install             # 首次
npm run dev                           # = build:content + vite，http://127.0.0.1:4201
```

生产预览：`npm run build && npm run preview`（同样 4201）。

## 目录

- `content/`：taxonomy.json、refs.json、versions.json、meta.json、cases/*.json
- `examples/`：案例代码，文件名为案例 id 的下划线形式
- `research/`：TASKS.md（任务清单）、SOURCES.md（来源）
- `reports/VERIFY.md`：每个案例的验证状态、命令与输出；`reports/logs/` 为原始输出
- `scripts/build_content.py`：合并案例与代码为站点用 bundle

## 验证说明

案例在 Python 3.12.14 + pydantic 2.14.4 上实测通过；Python 3.11 与网站前端未实测，详见 `reports/VERIFY.md`。

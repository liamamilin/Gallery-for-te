# Pytest Gallery

按「用户想完成的事」组织的 [pytest](https://docs.pytest.org/) 操作案例库：fixtures、parametrize、marks、tmp_path、monkeypatch、approx、caplog、pytest-asyncio，面向 LLM 应用测试。共 **12** 个独立可运行案例。

每个 `examples/*.py` 是驱动脚本：写入临时测试文件 → 调用 `pytest.main` / `python -m pytest` → 打印中文摘要 → 末行 `PASS`。

## 运行案例

```bash
cd Gallery_Taxonomy/eval-observability/pytest
python3 -m venv .venv && source .venv/bin/activate   # Python >= 3.10
pip install -r requirements.txt
python examples/basic_first_test.py
```

批量验证：

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4341）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev                           # http://127.0.0.1:4341
```

## 目录

- `content/`：taxonomy、refs、versions、meta、cases
- `examples/`：驱动脚本
- `fixtures/`：驱动运行时临时测试目录（可忽略）
- `research/`、`reports/`、`scripts/`

## 验证说明

Python 3.10.13 + pytest 9.2.0 + pytest-asyncio 1.5.0：**12/12** 退出码 0 且打印 `PASS`。其中 `asyncio-mock-llm` 为本地 Fake LLM，标记 `mock`；其余 `local`。详见 `reports/VERIFY.md`。

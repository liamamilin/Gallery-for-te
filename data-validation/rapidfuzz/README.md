# RapidFuzz Gallery

按「用户想完成的事」组织的 [rapidfuzz](https://github.com/rapidfuzz/RapidFuzz) 操作案例库：相似度族、extract/extractOne、score_cutoff、cdist、Levenshtein、中文匹配、近重复去重、本地工具路由。共 **10** 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/data-validation/rapidfuzz
python3 -m venv .venv && source .venv/bin/activate   # Python >= 3.10
pip install -r requirements.txt
python examples/fuzz_ratio_family.py
```

`process.cdist` 案例需要 `numpy`（已写入 requirements.txt）。其余案例仅依赖 rapidfuzz。无外网。

批量验证：

```bash
python scripts/verify_examples.py   # 要求退出码 0 且末行 PASS
```

## 启动网站（端口 4206）

```bash
python3 scripts/build_content.py
npm --prefix site install             # 首次
npm run dev                           # http://127.0.0.1:4206
```

## 目录

- `content/`：taxonomy、refs、versions、meta、cases
- `examples/`：案例代码（id 下划线形式）
- `research/`：TASKS.md、SOURCES.md
- `reports/VERIFY.md` 与 `reports/logs/`
- `scripts/build_content.py`、`scripts/verify_examples.py`

## 验证说明

Python 3.10.13 + rapidfuzz 3.14.5（+ numpy 2.2.6 用于 cdist）：**10/10** 退出码 0 且打印 `PASS`，全部 `local`。详见 `reports/VERIFY.md`。

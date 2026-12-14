# Unstructured Gallery

按「用户想完成的事」组织的操作案例库。partition text/html/pdf、to_dict、chunk_by_title、清洗、依赖探测。 共 **8** 个独立可运行案例。

## 运行案例

```bash
cd Gallery_Taxonomy/rag-vector/unstructured
# 推荐使用上级共享 venv：../.venv_gallery
source ../.venv_gallery/bin/activate   # Python >= 3.10
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

需 NLTK punkt_tab；PDF 若 extras 不足走 PARTIAL 分支。设置 NLTK_DATA。

批量验证：

```bash
python scripts/verify_examples.py   # 要求退出码 0 且末行 PASS
```

## 启动网站（端口 4318）

```bash
python3 scripts/build_content.py
npm --prefix site install             # 首次
npm run dev                           # http://127.0.0.1:4318
```

## 目录

- `content/`：taxonomy、refs、versions、meta、cases
- `examples/`：案例代码（id 下划线形式；`_*.py` 为共享辅助，不单独成案）
- `research/`：TASKS.md、SOURCES.md
- `reports/VERIFY.md` 与 `reports/logs/`
- `scripts/build_content.py`、`scripts/verify_examples.py`

## 验证说明

详见 `reports/VERIFY.md`。

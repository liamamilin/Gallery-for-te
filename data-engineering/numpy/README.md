# numpy Gallery

NumPy：数组创建、广播、索引、线性代数、随机与 npy 存取。

## 启动网站

需要 Node.js 20+。

```bash
cd Gallery_Taxonomy/data-engineering/numpy
npm --prefix site install   # 首次
npm run dev
```

浏览器打开：http://127.0.0.1:4522/

## 运行案例

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python examples/<case>.py
```

## 目录

| 路径 | 说明 |
|---|---|
| `content/taxonomy.json` | 任务分类 |
| `content/cases/` | 案例元数据 |
| `examples/` | 完整可运行 Python |
| `research/` | 调研与验证 |
| `reports/` | 审查报告 |
| `site/` | 可浏览网站 |

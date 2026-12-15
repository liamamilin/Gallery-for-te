# matplotlib Gallery

Matplotlib：折线/散点/柱/直方、子图、双轴、注释与 imshow，Agg 导出 PNG。

## 启动网站

需要 Node.js 20+。

```bash
cd Gallery_Taxonomy/data-engineering/matplotlib
npm --prefix site install   # 首次
npm run dev
```

浏览器打开：http://127.0.0.1:4526/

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

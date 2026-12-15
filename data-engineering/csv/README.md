# csv Gallery

csv 标准库：reader/writer、Dict*、方言引用、Sniffer、坏行与批量写。

## 启动网站

需要 Node.js 20+。

```bash
cd Gallery_Taxonomy/data-engineering/csv
npm --prefix site install   # 首次
npm run dev
```

浏览器打开：http://127.0.0.1:4529/

## 运行案例

```bash
python3 -m venv .venv
source .venv/bin/activate
# 仅标准库，无需 pip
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

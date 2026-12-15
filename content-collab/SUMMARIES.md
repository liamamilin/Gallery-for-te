# content-collab Operation Galleries — 交付摘要

日期：2026-12-15  
共享环境：`content-collab/.venv_gallery`  
生成器：`_gen_galleries.py` + `_gen_rest.py`  
总计：**64** 案例 / **7** 包

| 包 | 端口 | 案例数 | 验证 | 覆盖要点 |
|---|---:|---:|---|---|
| python-pptx | 4507 | 10 | local 10/10 | 新建/版式页、占位符、文本框、形状、表格、柱状图、图片、备注、打开 |
| openpyxl | 4508 | 9 | local 9/9 | 读写、样式、合并、多表、冻结、行列尺寸、公式、柱状图 |
| pillow | 4509 | 9 | local 9/9 | 新建/JPEG、缩放、裁剪、旋转、缩略图、绘制、模糊、合成 |
| markdown-it-py | 4510 | 9 | local 9/9 | render/table、token、标题提取、disable、linkify、fence、落盘、inline |
| reportlab | 4511 | 9 | local 9/9 | Canvas 文本/图形/多页、Platypus 段/表/文档、插图、A4、字体 |
| moviepy | 4512 | 9 | formal 6 + analysis 3 | Color/ImageClip、拼接叠放截取缩放、Text/Audio/write_videofile **仅表面**（无真实编码） |
| svgwrite | 4513 | 9 | local 9/9 | rect/circle/line、text、g、transform、path、渐变、保存校验 |

## 启动

```bash
cd Gallery_Taxonomy/content-collab/<pkg>
source ../.venv_gallery/bin/activate
python3 scripts/build_content.py
npm --prefix site install   # 首次
npm run dev                 # 见上表端口
```

## moviepy 说明

按要求**不做** `write_videofile` 端到端编码。案例通过 import/API 表面与内存剪辑属性断言；`verification.status` 为 `formal` 或 `analysis`，预期导出流程写在案例说明中。

# python-pptx Gallery

python-pptx：创建与编辑 PowerPoint（.pptx）幻灯片、文本、表格、图表与备注。 共 **10** 个独立案例。

## 运行案例

```bash
cd Gallery_Taxonomy/content-collab/python-pptx
source ../.venv_gallery/bin/activate
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

PowerPoint OOXML 读写；无外网。

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4507）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev
```

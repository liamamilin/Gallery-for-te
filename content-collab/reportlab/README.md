# reportlab Gallery

reportlab：用 Canvas/Platypus 生成 PDF 文档。 共 **9** 个独立案例。

## 运行案例

```bash
cd Gallery_Taxonomy/content-collab/reportlab
source ../.venv_gallery/bin/activate
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

本地生成 PDF；中文需自备字体。

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4511）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev
```

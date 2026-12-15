# openpyxl Gallery

openpyxl：读写 Excel（.xlsx）单元格、样式、多表、公式与图表。 共 **9** 个独立案例。

## 运行案例

```bash
cd Gallery_Taxonomy/content-collab/openpyxl
source ../.venv_gallery/bin/activate
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

Excel OOXML；公式不在库内计算。

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4508）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev
```

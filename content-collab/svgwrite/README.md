# svgwrite Gallery

svgwrite：用 Python 生成 SVG 矢量图。 共 **9** 个独立案例。

## 运行案例

```bash
cd Gallery_Taxonomy/content-collab/svgwrite
source ../.venv_gallery/bin/activate
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

纯矢量写出；无外网。

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4513）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev
```

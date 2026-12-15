# Pillow Gallery

Pillow：创建、变换、绘制与滤镜处理光栅图像。 共 **9** 个独立案例。

## 运行案例

```bash
cd Gallery_Taxonomy/content-collab/pillow
source ../.venv_gallery/bin/activate
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

本地图像处理；无外网。

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4509）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev
```

# moviepy Gallery

moviepy：视频剪辑构造/合成/变换；本库验证为 formal/analysis，不做真实编码。 共 **9** 个独立案例。

## 运行案例

```bash
cd Gallery_Taxonomy/content-collab/moviepy
source ../.venv_gallery/bin/activate
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

禁止 e2e write_videofile 编码；仅 API/表面与内存对象检查。

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4512）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev
```

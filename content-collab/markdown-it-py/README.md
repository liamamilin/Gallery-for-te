# markdown-it-py Gallery

markdown-it-py：Markdown 渲染、token 解析与规则/插件配置。 共 **9** 个独立案例。

## 运行案例

```bash
cd Gallery_Taxonomy/content-collab/markdown-it-py
source ../.venv_gallery/bin/activate
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

纯文本转换；linkify 需额外依赖。

```bash
python scripts/verify_examples.py
```

## 启动网站（端口 4510）

```bash
python3 scripts/build_content.py
npm --prefix site install
npm run dev
```

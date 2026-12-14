# Gallery Taxonomy

大模型领域 Python 模块 **Operation Gallery** 总库。按「技术领域 → 包」组织；一包一独立案例库。

清单来源：[project-list.md](project-list.md)  
进度明细：[PROGRESS.md](PROGRESS.md)  
建设方法：Operation Gallery Generator skill（R Graph Gallery 范式）

## 结构

```text
Gallery_Taxonomy/<theme>/<package>/
```

| 主题目录 | 中文 |
| --- | --- |
| [model-loading-training](model-loading-training/) | 模型加载与训练 |
| [model-api](model-api/) | 模型 API 调用 |
| [data-validation](data-validation/) | 数据处理与验证 |
| [rag-vector](rag-vector/) | RAG 与向量检索 |
| [agent-workflows](agent-workflows/) | Agent 与工作流 |
| [api-serving](api-serving/) | API 服务与推理部署 |
| [eval-observability](eval-observability/) | 评估与可观测性 |
| [stdlib](stdlib/) | Python 标准库 |

## 状态摘要

- 包总数：59
- 已完成（含 langchain 迁入）：59
- 脚手架工具：`scripts/bootstrap_gallery.sh`、`_shared/gallery-kit/`
- 兄弟备份：`../langchain-gallery-v2/`（以本总库路径为准）

## 在线总索引（GitHub Pages）

仓库：[liamamilin/Gallery-for-te](https://github.com/liamamilin/Gallery-for-te)  
Actions 构建 `_site/` 并部署 Pages：首页按主题组织全部 Gallery，点击进入共享 Viewer 浏览案例。

本地预览静态站：

```bash
python3 scripts/prepare_pages.py
# 用任意静态服务器打开 _site/，例如：
python3 -m http.server -d _site 4170
```

## 启动某个 Gallery（本地开发）

```bash
cd <theme>/<package>
npm --prefix site install   # 首次
npm run dev                 # 端口见该包 README
```

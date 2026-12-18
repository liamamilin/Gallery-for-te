#!/usr/bin/env python3
"""Wave 2D content upgrade: llama-index, qdrant-client, pymilvus, sentence-transformers, pymupdf (40 cases)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "rag-vector/llama-index": {
        "taxonomy": [
            {
                "id": "ingest",
                "name": "把文档读进知识库（数据加载）",
                "description": "从内存字符串或整个本地文件夹一键读入文档对象，自动带上来源路径和标签。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["docs", "手动构造内存文档"],
                    ["dir", "一键扫目录读文件"],
                ],
            },
            {
                "id": "index-query",
                "name": "建向量索引、搜片段与直接问答",
                "description": "把文档建成 `VectorStoreIndex`，按需只召回最相关的原始段落（Retriever），或一步直接让大模型总结回答（QueryEngine）。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["index", "构建向量索引"],
                    ["query", "一步问答引擎（QueryEngine）"],
                    ["retrieve", "只召回相关段落（Retriever）"],
                ],
            },
            {
                "id": "chat-persist",
                "name": "多轮知识库聊天与索引落盘复用",
                "description": "升级成记住上下文的多轮聊天引擎（Chat Engine），并把建好的索引存到硬盘下次秒加载。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["chat", "多轮对话（Chat Engine）"],
                    ["persist", "索引存硬盘与重加载"],
                ],
            },
            {
                "id": "common",
                "name": "全局模型配置与零费用离线冒烟",
                "description": "通过 `Settings` 统一配置嵌入模型与聊天模型，先用内置 `MockEmbedding` 免下载免花钱验证管线。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["settings", "全局 Settings 与离线 Mock"],
                ],
            },
        ],
        "cases": {
            "chat-engine-light": {
                "title": "用 as_chat_engine 把知识库变成支持追问的多轮聊天机器人",
                "goal": "`as_query_engine` 每次提问都是独立单轮（问完“退货几天”再追问“那运费呢？”它不知道你在说同一个订单）。换成 `index.as_chat_engine()` 后，LlamaIndex 会自动记住历史对话并结合知识库做多轮连续追问。",
                "result_summary": "在离线 Mock 环境下跑通两轮连续 `chat.chat(...)` 调用，验证多轮知识库对话管线畅通。",
                "explain": [
                    {"target": "index.as_chat_engine(similarity_top_k=2)", "text": "一行把静态索引变成有状态的多轮聊天会话；每次 `chat.chat(问题)` 都会自动召回最相关的 2 段资料并结合历史上下文生成回复。"},
                    {"target": "与 as_query_engine 的分工", "text": "单次查资料、接口问答用 `as_query_engine`（无状态、更省 Token）；给用户做可连续追问的客服窗口用 `as_chat_engine`。"},
                    {"target": "chat.reset() 清空对话开启新话题", "text": "聊完一个主题想重新开始时，调 `chat.reset()` 即可清空聊天记忆，不用重新建索引。"},
                ],
                "modify": [
                    {"change": "切换更明确先改写问题再检索的聊天模式", "how": "传参 `index.as_chat_engine(chat_mode='condense_plus_context', similarity_top_k=2)`，适合代词追问较多的场景。"},
                    {"change": "接上真实本地 Ollama 模型跑真实语义问答", "how": "把 `apply_mocks()` 换成设置 `Settings.llm = Ollama(...)` 和 `Settings.embed_model = OllamaEmbedding(...)`。"},
                ],
                "limits": "本案例为保证离线秒跑使用了 `MockLLM` 和 `MockEmbedding`，返回文本仅用于验证 API 与调用链路，不代表真实大模型的语义理解质量。",
            },
            "directory-reader-txt": {
                "title": "用 SimpleDirectoryReader 一键把整个文件夹里的文档批量读进 LlamaIndex",
                "goal": "实际知识库文档通常散落在某个文件夹里（`.txt`、`.md`、`.pdf` 等）。不用自己写循环逐个打开文件，LlamaIndex 自带的 `SimpleDirectoryReader` 一行代码就能把目录下所有受支持的文件全部加载成 `Document` 列表。",
                "result_summary": "扫描 `fixtures/docs` 目录并把其中的 `.txt` 文件批量加载为带来源路径元数据的 `Document` 列表。",
                "explain": [
                    {"target": "SimpleDirectoryReader(str(DOCS)).load_data()", "text": "自动根据文件后缀挑选对应解析器，把目录下所有文档统一变成标准 `Document` 对象列表，方便直接喂给 `VectorStoreIndex.from_documents(docs)`。"},
                    {"target": "自动附带 file_name / file_path 元数据", "text": "加载出来的每个 `Document.metadata` 里会自动记下它来自哪个文件名，后面回答问题就能追溯出处。"},
                    {"target": "默认只扫当前一层目录", "text": "如果文档分散在多层子文件夹里，需要显式传 `recursive=True` 才会递归扫描。"},
                ],
                "modify": [
                    {"change": "递归扫描所有子目录，且只加载 `.md` 和 `.txt` 文件", "how": "写成 `SimpleDirectoryReader(str(DOCS), recursive=True, required_exts=['.md', '.txt']).load_data()`。"},
                    {"change": "文件特别多时开启多进程并行加速读取", "how": "在 `load_data(num_workers=4)` 里传入并发进程数。"},
                ],
                "limits": "读取 PDF、Word 等复杂格式时需安装对应解析依赖（如 `pypdf`、`docx2txt`）；遇到超大扫描件 PDF 仍需先走 OCR 流程。",
            },
            "load-documents-simple": {
                "title": "用 Document(text=..., metadata=...) 手动构造内存文档对象",
                "goal": "当你的文本不是来自本地文件，而是刚从数据库、网页爬虫或接口拿回来的字符串时，只需用 `Document(text=..., metadata={...})` 把它包成 LlamaIndex 认识的标准文档对象，就能直接送进索引和检索流程。",
                "result_summary": "成功在内存中构造包含正文和 `id` 标签的两条 `Document` 对象并验证字段完整。",
                "explain": [
                    {"target": "Document(text='...', metadata={'id': 'c1'})", "text": "`text` 存放给向量化和模型阅读的正文内容，`metadata` 存放来源编号、作者、更新时间等结构化标签。"},
                    {"target": "metadata 默认会参与向量化与提示词", "text": "LlamaIndex 的一个贴心细节：默认情况下 `metadata` 也会被拼进发给嵌入模型和 LLM 的内容里；如果存了内部 UUID 不想干扰语义，可配置 `excluded_embed_metadata_keys`。"},
                    {"target": "灵活对接任意数据源", "text": "不管是 SQLite 查出来的行、Notion API 拉回来的笔记，还是用户刚贴进来的文本，转成 `list[Document]` 就能复用整套 LlamaIndex 生态。"},
                ],
                "modify": [
                    {"change": "把内部 ID 排除在向量化计算之外（避免干扰语义相似度）", "how": "构造时加上 `excluded_embed_metadata_keys=['id']`。"},
                    {"change": "指定固定的 `doc_id` 方便日后增量更新或删除", "how": "传入 `Document(text='...', doc_id='cat-001')`。"},
                ],
                "limits": "单条 `Document` 正文如果长达几万字，建索引时会被自动切分成多个更小的 `Node`（块），切块粒度取决于 `Settings.chunk_size`。",
            },
            "persist-reload-index": {
                "title": "把建好的向量索引保存到硬盘（persist），下次启动直接秒加载不用重算向量",
                "goal": "给几千篇文档算一次向量可能要花好几分钟甚至不少 API 费用；如果每次重启脚本都要重新 `from_documents`，实在太浪费。用 `index.storage_context.persist(persist_dir=...)` 把索引存到文件夹，下次用 `load_index_from_storage` 一秒恢复！",
                "result_summary": "先建索引并持久化写入 `fixtures/storage` 目录，再通过 `StorageContext` + `load_index_from_storage` 完整读回并验证可用。",
                "explain": [
                    {"target": "index.storage_context.persist(persist_dir=...)", "text": "把内存里的文档节点、向量数据和索引结构全部序列化成 JSON 文件存进指定文件夹。"},
                    {"target": "StorageContext.from_defaults(persist_dir=...) + load_index_from_storage", "text": "程序重启后指向同一个文件夹即可把整套索引原样恢复进内存，零 Embedding 费用、秒级启动。"},
                    {"target": "重加载时必须保持同一个嵌入模型", "text": "恢复索引后做查询时，`Settings.embed_model` 必须和当初建索引时用的是同一个模型（维度和语义空间一致），否则查出来全是错的。"},
                ],
                "modify": [
                    {"change": "写一段“硬盘有索引就直接加载，没有才新建并保存”的标准启动模板", "how": "判断 `if STORE.exists(): index = load_index_from_storage(...) else: index = VectorStoreIndex.from_documents(docs); index.storage_context.persist(STORE)`。"},
                    {"change": "数据量上万条后换成专业外部向量库持久化", "how": "把默认本地 JSON 存储替换成 `ChromaVectorStore` 或 `QdrantVectorStore`，内存占用更低、检索更快。"},
                ],
                "limits": "默认的 `persist` 会把所有向量以明文 JSON 存到磁盘，启动时全量加载进内存，适合中小规模（几千段文本以内）；超大规模知识库请接入 Chroma / Qdrant / Milvus。",
            },
            "query-engine-basic": {
                "title": "用 as_query_engine 跑通“检索相关文档 + 大模型总结作答”一站式 RAG",
                "goal": "不想自己手动写“先搜向量 → 再拼 Prompt → 再调大模型”三段胶水代码？LlamaIndex 最招牌的快捷入口就是 `index.as_query_engine()`：传入一个问题，它自动帮你完成召回、拼上下文、调用模型生成答案并附带参考出处。",
                "result_summary": "构建包含首都事实的索引并调用 `qe.query('法国的首都是哪里？')`，在离线 Mock 模式下验证完整查询管线跑通。",
                "explain": [
                    {"target": "qe = index.as_query_engine(similarity_top_k=1)", "text": "一行把索引包装成问答引擎；`similarity_top_k=1` 表示每次提问先从库里捞出最相关的 1 段文档喂给模型参考。"},
                    {"target": "resp.response 与 resp.source_nodes", "text": "`str(resp)` 或 `resp.response` 是最终回答文本，而 `resp.source_nodes` 里完整保留了这次回答参考了哪几段原文以及各自的相似度分数，方便做引用溯源。"},
                    {"target": "适合单轮知识库精准问答", "text": "不需要维护会话状态，非常适合做文档搜索框、API 问答接口或批处理问答评测。"},
                ],
                "modify": [
                    {"change": "把返回改成流式打字机输出", "how": "创建时传 `index.as_query_engine(streaming=True)`，然后调用 `resp.print_response_stream()`。"},
                    {"change": "多召回几段原文提高复杂问题覆盖率", "how": "把 `similarity_top_k=1` 调大到 `3` 或 `5`。"},
                ],
                "limits": "本例用 `MockLLM` 离线跑通流程，输出文本是模拟占位符；接入真实问答时需在 `Settings.llm` 配置真实本地 Ollama 或云端大模型。",
            },
            "retriever-topk": {
                "title": "只搜不生成：用 as_retriever 直接捞出最相关的 Top-3 原始段落（Node）",
                "goal": "有时候你并不想让 LlamaIndex 直接替你调大模型写回答——比如你想自己检查召回质量、把召回结果丢给自定义 Prompt、或者和其他检索路做混合融合。此时用 `index.as_retriever(similarity_top_k=3)`，只拿最相关的原始段落和分数即可。",
                "result_summary": "对 5 条文档建索引后调用 `retriever.retrieve('主题 2')`，精准返回 Top-3 节点对象列表。",
                "explain": [
                    {"target": "retriever = index.as_retriever(similarity_top_k=3)", "text": "只执行向量检索这一步、完全不触发聊天大模型调用，速度极快且省去 LLM 费用。"},
                    {"target": "NodeWithScore 对象（node.text 与 node.score）", "text": "返回的每个元素都装着召回出来的原文段落（`n.text`）、原始标签（`n.metadata`）以及相似度得分（`n.score`），排查 RAG 效果差到底是“没搜到”还是“模型答不好”时必备。"},
                    {"target": "调试 RAG 的黄金第一步", "text": "每次觉得知识库答非所问，先用 `as_retriever` 打印前 3 条召回段落看一眼——80% 的问题其实出在检索没捞对，而不是大模型笨。"},
                ],
                "modify": [
                    {"change": "按相似度分数阈值过滤掉不相关的凑数段落", "how": "拿到 `nodes` 后过滤 `[n for n in nodes if (n.score or 0) >= 0.7]`，或搭配 `SimilarityPostprocessor(similarity_cutoff=0.7)`。"},
                    {"change": "打印每条召回结果的得分和前 50 字预览", "how": "循环 `for n in nodes: print(round(n.score or 0, 4), n.text[:50])`。"},
                ],
                "limits": "本例使用 `MockEmbedding` 验证 Top-K 检索接口形态，得分不代表真实语义相似度；生产检索请替换真实嵌入模型。",
            },
            "settings-mock-embedding": {
                "title": "用全局 Settings 配好嵌入模型，并用 MockEmbedding 零依赖测通向量生成",
                "goal": "新版 LlamaIndex 废除了老旧繁琐的 `ServiceContext`，所有全局默认模型（聊天模型、嵌入模型、切块大小）现在全收拢在 `Settings` 单例里。本案例展示如何显式配置 `Settings.embed_model = MockEmbedding(embed_dim=16)` 并验证生成的向量维度。",
                "result_summary": "成功设置 16 维 `MockEmbedding`，把测试句子编成长度为 16 的浮点向量并打印前 4 维数值。",
                "explain": [
                    {"target": "Settings.embed_model 全局默认嵌入模型", "text": "只要在这里设好一次，后面建索引（`VectorStoreIndex`）、检索和查询都会自动共用它，避免不配置时默认去找 OpenAI 而报缺 Key 错误。"},
                    {"target": "MockEmbedding(embed_dim=16)（单元测试神器）", "text": "无需联网、无需下载几百 MB 权重文件，瞬间吐出指定维度的确定性假向量，非常适合放在 CI 流水线里跑管线回归测试。"},
                    {"target": "emb.get_text_embedding('...') 单独调用编码", "text": "你也可以随时直接调用嵌入模型把任意一句话变成浮点数列表，检查维度或送入其他向量库。"},
                ],
                "modify": [
                    {"change": "顺手全局调整默认文档切块大小", "how": "加上 `Settings.chunk_size = 512` 和 `Settings.chunk_overlap = 50`。"},
                    {"change": "一键切换成真实本机 HuggingFace 或 Ollama 嵌入模型", "how": "安装对应扩展包后把 `Settings.embed_model` 换成 `HuggingFaceEmbedding(model_name='BAAI/bge-small-zh-v1.5')` 或 `OllamaEmbedding(...)`。"},
                ],
                "limits": "`MockEmbedding` 生成的向量没有真实语义含义，只用来验证代码逻辑、维度对齐和离线 CI 冒烟，绝不可用于真实生产检索。",
            },
            "vector-store-index-build": {
                "title": "一行代码把文档列表建成 VectorStoreIndex（LlamaIndex 最核心索引）",
                "goal": "把一堆散乱的 `Document` 变成能毫秒级语义搜索的知识库，在 LlamaIndex 里核心就一行：`VectorStoreIndex.from_documents(docs)`。它会在幕后自动帮你完成“切分成块（Node）→ 调嵌入模型算向量 → 存入内存索引”全套流水线。",
                "result_summary": "把 3 条中文短文档成功构建成 `VectorStoreIndex` 实例并打印类名验证。",
                "explain": [
                    {"target": "VectorStoreIndex.from_documents(docs)", "text": "高度封装的建索引入口：自动读取全局 `Settings` 里的切分器和嵌入模型，一步产出可查询、可检索、可持久化的索引对象。"},
                    {"target": "从索引衍生出三种用法", "text": "建好这一个 `index` 后，你可以按需调 `.as_retriever()` 只搜原文、`.as_query_engine()` 单轮问答，或 `.as_chat_engine()` 多轮聊天。"},
                    {"target": "支持建完后动态追加新文档", "text": "后面新来一篇文档不用推倒重建，直接调 `index.insert(Document(text='新文档'))` 就能增量加进去。"},
                ],
                "modify": [
                    {"change": "在建索引时开启进度条查看大批量文档处理进度", "how": "传参 `VectorStoreIndex.from_documents(docs, show_progress=True)`。"},
                    {"change": "往建好的索引里增量追加一篇新文档", "how": "调用 `index.insert(Document(text='新增的一条知识点'))`。"},
                ],
                "limits": "默认内存索引在进程退出后会丢失（持久化见 `persist-reload-index`）；本例用 `MockEmbedding` 离线验证流程，生产请换真实语义嵌入模型。",
            },
        },
    },
    "rag-vector/qdrant-client": {
        "taxonomy": [
            {
                "id": "client-collection",
                "name": "免装服务内存建库与集合管理",
                "description": "用 `QdrantClient(':memory:')` 零配置体验 Qdrant 向量数据库，学会建集合、设向量维度与距离公式、查看集合清单。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["memory", "纯内存初始化"],
                    ["collection", "集合列表与配置查看"],
                ],
            },
            {
                "id": "upsert-search",
                "name": "写入向量点与 Top-K 相似度搜索",
                "description": "用 `PointStruct` 把编号、向量和业务标签（payload）一起写入，并用新版 `query_points` 找出最相近的向量。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["upsert", "写入或覆盖向量点"],
                    ["search", "向量相似度检索"],
                ],
            },
            {
                "id": "filter-payload",
                "name": "按业务标签过滤、更新与分页遍历",
                "description": "搜索时按 `lang=zh` 等属性精准过滤、原地修改某条记录的标签字段，以及不靠向量分页把全库记录拉出来。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["filter", "按标签条件过滤搜索"],
                    ["payload", "更新标签与分页遍历"],
                ],
            },
            {
                "id": "delete-ops",
                "name": "按 ID 精确删除过期向量",
                "description": "清理已下架或过期的向量点，并实时核对集合剩余总条数。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["delete", "按 ID 删除记录"],
                ],
            },
        ],
        "cases": {
            "collection-info-list": {
                "title": "列出 Qdrant 里的全部集合，并检查每个集合的向量维度和距离算法",
                "goal": "在同一个 Qdrant 实例里通常会按业务建好几个集合（比如商品向量库、文档向量库），每个集合的向量维度和距离公式（余弦、欧氏、点积）可能不同。本案例演示如何列出全部集合名，并读取指定集合的底层配置参数。",
                "result_summary": "创建使用欧氏距离（`EUCLID`）和点积（`DOT`）的两个集合，成功列出全部集合名并读出集合 `a` 的距离配置。",
                "explain": [
                    {"target": "client.get_collections().collections", "text": "返回当前实例里所有已存在集合的列表，常用来在启动脚本里检查某个集合是不是已经建好了（也可以直接调 `client.collection_exists('a')`）。"},
                    {"target": "client.get_collection('a') 读取详细体检信息", "text": "能查到该集合的向量维度 `size`、距离度量 `distance`、当前点数 `points_count` 和健康状态 `status`，排查“向量维度不匹配”报错时非常好用。"},
                    {"target": "三种常见距离度量怎么选", "text": "`COSINE`（余弦）最通用，适合绝大多数文本嵌入；`DOT`（点积）适合已经做过 L2 归一化的向量（算得更快）；`EUCLID`（欧氏距离）常用于图像或坐标空间。"},
                ],
                "modify": [
                    {"change": "判断集合不存在时才新建，避免重复建集合报错", "how": "写成 `if not client.collection_exists('a'): client.create_collection(...)`。"},
                    {"change": "打印集合当前一共存了多少条向量点", "how": "读取 `info.points_count` 或调用 `client.count('a', exact=True).count`。"},
                ],
                "limits": "集合一旦创建完成，它的向量维度 `size` 和距离算法 `distance` 就不能原地修改；如果以后换了不同维度的嵌入模型，必须新建集合重新导入。",
            },
            "delete-points-by-id": {
                "title": "按 ID 精确删除 Qdrant 里的向量点，并核对剩余总数",
                "goal": "知识库里某篇文章删掉了或者某个商品下架了，必须把对应的向量点从 Qdrant 里清掉，避免继续被用户搜出来。本案例演示用 `PointIdsList` 按编号精准删除，并用 `count(..., exact=True)` 确认最新总数。",
                "result_summary": "插入 3 条点后删掉 ID 为 2 的点，核对精确计数 `count_after_delete=2`。",
                "explain": [
                    {"target": "points_selector=m.PointIdsList(points=[2])", "text": "显式指定要删掉哪些点 ID（支持一次传多个 ID 批量删除，如 `[2, 5, 9]`）。"},
                    {"target": "client.count('docs', exact=True).count", "text": "`exact=True` 会强制统计精确条数（在大集群上默认 `exact=False` 只返回近似估计值），删完核对数据时记得加上它。"},
                    {"target": "也支持按 payload 条件整批删除", "text": "如果一篇文章切成了 20 个块，每个块都在 `payload` 里标了 `doc_id='manual_v1'`，可以直接传 `FilterSelector` 一把删光整篇文章的所有块。"},
                ],
                "modify": [
                    {"change": "按条件一次性删光所有 `status='archived'` 的旧向量", "how": "把 `points_selector` 换成 `m.FilterSelector(filter=m.Filter(must=[m.FieldCondition(key='status', match=m.MatchValue(value='archived'))]))`。"},
                    {"change": "一次批量删多个 ID", "how": "直接把 `points=[2]` 改成 `points=[1, 3]`。"},
                ],
                "limits": "删除操作立即生效且无法撤销；在远程 Qdrant 服务上默认可能是异步刷盘，若希望删除立刻对下一次查询可见，可传 `wait=True`。",
            },
            "filter-by-payload": {
                "title": "向量搜索时叠加 Payload 条件过滤（只搜 lang='zh' 的中文向量）",
                "goal": "在 Qdrant 里，每条向量附带的业务属性字典叫 **Payload**（类似标签或元数据）。本案例演示如何在做相似度搜索时传一个 `Filter`，强制只返回 `lang == 'zh'` 的中文记录，哪怕英文记录的向量距离更近也会被直接筛掉。",
                "result_summary": "虽然英文记录（id=2）的向量离查询更近，但加上 `lang='zh'` 过滤条件后，精准只返回中文记录（id=1 和 id=3）。",
                "explain": [
                    {"target": "m.Filter(must=[m.FieldCondition(key='lang', match=m.MatchValue(value='zh'))])", "text": "`must` 相当于 SQL 里的 `AND`（必须全部满足）；还可以用 `should` 表示 `OR`（满足其一即可）、`must_not` 表示排除。"},
                    {"target": "先过滤还是边过滤边搜？Qdrant 自动优化", "text": "相比某些数据库“先拿 Top-10 再事后过滤导致结果不够数”，Qdrant 在底层图索引遍历时直接融合过滤条件，既准又快、不会漏掉真正满足条件的匹配。"},
                    {"target": "天然支持嵌套 JSON payload", "text": "Qdrant 的 payload 支持深层嵌套字典和数组（如 `{'tags': ['vip', '2026']}`），比只支持扁平字段的向量库更灵活。"},
                ],
                "modify": [
                    {"change": "按数值范围过滤（例如价格在 100 到 500 之间）", "how": "把 `match=...` 换成 `range=m.Range(gte=100, lte=500)`。"},
                    {"change": "在远程生产服务上给高频过滤字段建索引提速", "how": "调用 `client.create_payload_index('docs', field_name='lang', field_schema='keyword')`。"},
                ],
                "limits": "在纯内存模式 `:memory:` 下直接暴力扫描过滤很快；部署到生产 Qdrant 服务器存上百万条向量时，务必给高频过滤的 payload 字段建 `payload_index` 否则查询会变慢。",
            },
            "memory-client-create": {
                "title": "用 QdrantClient(':memory:') 零安装启动本地内存向量库并建第一个集合",
                "goal": "很多人想试 Qdrant 却卡在“还要装 Docker 起服务”。其实 `qdrant-client` 内置了完整的本地 Python 引擎：只要传 `':memory:'`（或本地文件夹路径），不用起任何服务器就能跑通全套 API，写测试和做原型极其顺手。",
                "result_summary": "成功初始化内存客户端，建好 4 维余弦距离集合 `demo_memory`，并打印集合点数和状态。",
                "explain": [
                    {"target": "QdrantClient(':memory:') 零服务秒启动", "text": "和 SQLite 的 `:memory:` 一样，完全在当前进程内存里运行，不占端口、不留垃圾文件，跑完测试自动清空。"},
                    {"target": "vectors_config=m.VectorParams(size=4, distance=m.Distance.COSINE)", "text": "建集合时必须明确告诉 Qdrant 两个硬指标：每条向量有几个浮点数（`size`，必须和你的嵌入模型输出维度严格一致）以及用什么距离算法算相似度。"},
                    {"target": "本地开发无缝切换生产集群", "text": "开发测试用 `QdrantClient(':memory:')`，上线时只要把这一行改成 `QdrantClient(url='http://你的服务器:6333', api_key=...)`，后面所有业务代码完全不用动。"},
                ],
                "modify": [
                    {"change": "把数据持久保存到本地硬盘文件夹（依然无需 Docker）", "how": "只需把 `QdrantClient(':memory:')` 改成 `QdrantClient(path='./qdrant_local_db')`。"},
                    {"change": "对接常见 384 维或 1536 维真实文本嵌入模型", "how": "把 `size=4` 改成实际模型维度（如 `384`、`768` 或 `1536`）。"},
                ],
                "limits": "本地 `:memory:` 和 `path=` 模式适合开发、单机脚本和中小规模数据集；高并发多进程读写、分布式分片或千万级向量请部署官方 Qdrant 服务容器。",
            },
            "scroll-with-payload": {
                "title": "不用查向量，用 client.scroll 分页把集合里的记录全部拉出来浏览或导出",
                "goal": "当你想全库导出备份、批量清洗标签，或者做管理后台列表页时，手里根本没有“查询向量”。用 Qdrant 的 `client.scroll(limit=2)` 配合游标 `next_offset`，就能像数据库翻页一样稳定地把全库所有点一页页拉完。",
                "result_summary": "写入 5 条点后，用 `limit=2` 取出第一页 ID `[1, 2]` 并拿到下一页游标 `next_offset`，顺着游标可遍历全库。",
                "explain": [
                    {"target": "records, next_offset = client.scroll('docs', limit=2, ...)", "text": "`scroll` 返回二元组：当前这一页的记录列表，以及下一页的起点游标 `next_offset`；当 `next_offset` 变成 `None` 时就说明已经翻到最后一页了。"},
                    {"target": "with_payload=True, with_vectors=False 省带宽省内存", "text": "翻页浏览通常只需要看业务字段（payload），不需要把上千维的巨大浮点向量数组也拖回来，关掉 `with_vectors` 能大幅提速。"},
                    {"target": "支持叠加 scroll_filter 只遍历某类记录", "text": "比如只想导出所有 `lang='zh'` 的文档，把 `Filter` 传给 `scroll_filter=` 即可。"},
                ],
                "modify": [
                    {"change": "写一个 `while` 循环一次性把所有页全部遍历完", "how": "初始化 `offset = None`，循环调用 `records, offset = client.scroll('docs', limit=100, offset=offset)`，直到 `offset is None` 时 `break`。"},
                    {"change": "导出备份时把原始向量也一并拉出来", "how": "把 `with_vectors=False` 改成 `with_vectors=True`。"},
                ],
                "limits": "遍历超大集合期间如果同时有并发增删，页面边界可能会有轻微变动；千万级数据量不建议在单次 Web 请求里全量 `scroll` 进内存。",
            },
            "search-similarity": {
                "title": "用新版 query_points 拿查询向量做相似度检索，返回最相近的 Top-2",
                "goal": "往 Qdrant 存完向量后，最常用的就是拿一条查询向量去找出最相近的 Top-K 记录。注意：新版 `qdrant-client` 已用统一的 `client.query_points(...)` 取代老旧的 `client.search(...)`，本案例演示最新官方推荐写法。",
                "result_summary": "查询接近 `[1, 0, 0, 0]` 的向量，按余弦相似度从高到低准确命中 `id=1` 和 `id=3` 两条最近邻点。",
                "explain": [
                    {"target": "client.query_points(collection_name='docs', query=[...], limit=2)", "text": "统一的现代检索接口：既支持最基础的稠密向量近邻搜索，也兼容后续升级稀疏向量、混合检索与重排。"},
                    {"target": "余弦距离下 score 越接近 1 越相似", "text": "与 Chroma 返回“距离越小越好”相反，Qdrant 在 `COSINE` 度量下返回的 `point.score` 是余弦相似度（范围 -1 到 1），分数越高代表越相似！"},
                    {"target": "通过 res.points 读取命中的 id、score 和 payload", "text": "`query_points` 返回的对象把命中列表放在 `.points` 属性里，每条都自带 `p.id`、`p.score` 和 `p.payload`。"},
                ],
                "modify": [
                    {"change": "设置最低相似度门槛，太不相关的直接不返回", "how": "在 `query_points(...)` 里加上 `score_threshold=0.75`。"},
                    {"change": "把手工 4 维向量换成真实句向量检索", "how": "配合 `sentence-transformers` 把文档和问题编码成向量后分别传给 `upsert` 和 `query_points`。"},
                ],
                "limits": "查询向量的维度必须与建集合时声明的 `size` 严格一致，差一维都会直接报错；本例使用手工构造的 4 维小向量直观展示排序逻辑。",
            },
            "update-payload-fields": {
                "title": "用 set_payload 原地更新某条记录的业务状态，不动它的向量",
                "goal": "文档审核状态从 `draft`（草稿）变成了 `published`（已发布）、版本号升到 `rev=2`，但文章正文一字没改——这时候根本没必要重新算一遍向量再整条覆盖。用 `client.set_payload(...)` 就能只改标签字段，毫秒级完成局部更新！",
                "result_summary": "把点 `id=1` 的状态更新为 `published` 并新增 `rev=2`，用 `retrieve` 读回核对完全生效。",
                "explain": [
                    {"target": "client.set_payload(..., payload={'status': 'published', 'rev': 2}, points=[1])", "text": "`set_payload` 采用“局部合并”语义：只更新或新增你传入的这几个键，该点原来存的其他无关 payload 字段会被安全保留。"},
                    {"target": "client.retrieve('docs', ids=[1], with_payload=True)", "text": "按 ID 精确拉回指定点查看最新内容，相当于 SQL 里的按主键 `SELECT`，用来验证更新结果最直接。"},
                    {"target": "对比 set_payload vs overwrite_payload", "text": "只想改一两个字段用 `set_payload`；想把整张标签字典彻底清空换成全新字典才用 `overwrite_payload`。"},
                ],
                "modify": [
                    {"change": "删掉某条记录 payload 里不再需要的某个键（如 `temp_flag`）", "how": "调用 `client.delete_payload(collection_name='docs', keys=['temp_flag'], points=[1])`。"},
                    {"change": "按条件一次性把所有草稿批量改成已发布", "how": "把 `points=[1]` 换成 `points=m.Filter(must=[m.FieldCondition(key='status', match=m.MatchValue(value='draft'))])`。"},
                ],
                "limits": "如果文档的正文内容本身发生了变化，单改 payload 不会改变向量相似度，必须重新计算向量并用 `upsert` 覆盖整条点。",
            },
            "upsert-points": {
                "title": "用 PointStruct + upsert 写入带标签的向量点（新增与覆盖一步搞定）",
                "goal": "在 Qdrant 里，每条存储记录叫做一个 **Point（点）**，由三部分组成：唯一 `id`（整数或 UUID）、浮点数组 `vector`、以及任意 JSON 字典 `payload`。写入接口叫 `upsert`（update + insert），ID 不存在就新增、已存在就覆盖，重复运行天然幂等。",
                "result_summary": "成功向 `docs` 集合写入两条分别带中英文标签的 4 维向量点，并验证集合内点数准确。",
                "explain": [
                    {"target": "m.PointStruct(id=1, vector=[...], payload={'lang': 'zh', ...})", "text": "标准的点结构封装：ID 支持无符号整数或标准 UUID 字符串，向量长度必须和集合配置的 `size` 严丝合缝。"},
                    {"target": "client.upsert(...) 天然幂等不报错", "text": "不像普通 `insert` 遇到重复 ID 会报错，用 `upsert` 反复跑同一份同步脚本可以安全覆盖刷新，特别适合定时增量同步任务。"},
                    {"target": "批量写入效率远高于逐条循环", "text": "把几百条 `PointStruct` 装进同一个 `points=[...]` 列表一次 `upsert`，网络往返次数和建索引开销都会大幅下降。"},
                ],
                "modify": [
                    {"change": "用标准 UUID 字符串作为点 ID（避免分布式自增 ID 冲突）", "how": "导入 `import uuid`，写成 `id=str(uuid.uuid4())`（或基于内容哈希的 `str(uuid.uuid5(uuid.NAMESPACE_DNS, text))` 实现内容去重）。"},
                    {"change": "在远程服务器上确保写入落盘后再继续下一步查询", "how": "传参 `client.upsert(collection_name='docs', points=[...], wait=True)`。"},
                ],
                "limits": "Qdrant 自身不负责把文字变成向量（除非额外启用 FastEmbed 集成），因此 `vector` 字段需要你先用嵌入模型算好浮点列表再传入；单次批量建议控制在几百到上千条以防单包过大。",
            },
        },
    },
    "rag-vector/pymilvus": {
        "taxonomy": [
            {
                "id": "connect-collection",
                "name": "连本地轻量库与建集合（MilvusClient）",
                "description": "用新版极简 `MilvusClient` 直接连接本地单文件 Milvus Lite（像 SQLite 一样免装服务端），创建集合并查看结构信息。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["connect", "连接本地 Milvus Lite"],
                    ["schema", "建集合与查结构"],
                ],
            },
            {
                "id": "crud-search",
                "name": "向量插入、近邻搜索、条件查询与删除",
                "description": "完成 Milvus 日常四大核心操作：写入带标量属性的向量行、按向量搜 Top-K、按表达式精确查标量，以及按 ID 删除。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["insert", "批量插入向量行"],
                    ["search", "向量相似度搜索"],
                    ["query", "按条件表达式查标量"],
                    ["delete", "按 ID 删除记录"],
                ],
            },
            {
                "id": "index-drop",
                "name": "清理与删除集合",
                "description": "整表重建或清理临时测试集合时，用 `drop_collection` 一键彻底移除。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["drop", "删除整个集合"],
                ],
            },
        ],
        "cases": {
            "connect-milvus-lite": {
                "title": "用 MilvusClient(uri='*.db') 免装 Docker 直接连本地单文件 Milvus Lite",
                "goal": "很多人印象里 Milvus 是个重型分布式集群，本地学习门槛高。其实新版 `pymilvus` 推出了极简的 `MilvusClient` 和 **Milvus Lite**：只要把 `uri` 指向一个本地 `.db` 文件路径，就能像 SQLite 一样零服务端直接跑通全部 Milvus 代码！",
                "result_summary": "优先尝试连接本地 Milvus Lite 单文件数据库并验证连通；若当前环境未装 `milvus-lite` 则清晰提示改接外部服务。",
                "explain": [
                    {"target": "MilvusClient(uri='./local.db') 极简入口", "text": "新版 `MilvusClient` 大幅简化了老版本繁琐的 `connections.connect` + `Collection` 样板代码；`uri` 填本地 `.db` 文件走 Lite，填 `http://localhost:19530` 就秒切到独立部署的 Milvus 服务器。"},
                    {"target": "一套代码从笔记本平滑升到十亿级集群", "text": "开发和原型验证全在本地 `.db` 文件里完成，上线数据暴涨时只改 `uri` 和 `token`，业务代码几乎零改动。"},
                    {"target": "环境未装 Lite 时明确报错退出（EXTERNAL_REQUIRED）", "text": "如果当前系统架构暂未安装 `milvus-lite`，脚本会坦诚提示如何通过 Docker 启动 Milvus 服务，而不是悄无声息跳过。"},
                ],
                "modify": [
                    {"change": "改连本地 Docker 或远程部署的独立 Milvus 服务", "how": "把连接参数改为 `MilvusClient(uri='http://127.0.0.1:19530', token='root:Milvus')`。"},
                    {"change": "用完显式关闭客户端释放本地文件锁", "how": "在脚本末尾加上 `client.close()`。"},
                ],
                "limits": "`milvus-lite` 目前主要面向 Linux 和 macOS 本地开发/原型（Windows 需通过 WSL 或 Docker 跑服务端），且不支持大规模分布式集群特性。",
            },
            "create-collection-schema": {
                "title": "一行代码建好带指定向量维度和距离算法的 Milvus 集合",
                "goal": "以前用 Milvus 建表必须手写一大段 `FieldSchema`、`CollectionSchema` 和 `create_index`。现在用新版 `MilvusClient.create_collection(collection_name=..., dimension=4, metric_type='COSINE')`，一行就能自动配齐主键、向量列、动态扩展字段和默认索引！",
                "result_summary": "若旧表存在先清理，随后新建 4 维余弦距离集合 `gallery_demo` 并确认 `has_collection` 返回 `True`。",
                "explain": [
                    {"target": "dimension=4 与 metric_type='COSINE'", "text": "快速建表模式只需声明向量维度和距离度量（常用 `'COSINE'` 余弦或 `'L2'` 欧氏距离），Milvus 会自动建好 `id` 主键、向量列并自动创建向量索引，开箱就能搜。"},
                    {"target": "默认开启动态字段（enable_dynamic_field=True）", "text": "插入数据时可以随时附带 `color`、`lang`、`title` 等任意额外业务属性，不用提前把每一列都在 Schema 里写死。"},
                    {"target": "先 has_collection 再重建（测试脚本防冲突）", "text": "演示或测试脚本开头检查 `if client.has_collection(NAME): client.drop_collection(NAME)`，确保每次运行都是干净起点。"},
                ],
                "modify": [
                    {"change": "需要严格限定每一列类型和长度（生产严控 Schema）", "how": "用 `schema = client.create_schema()` 逐个调用 `schema.add_field(...)` 再传给 `create_collection(..., schema=schema)`。"},
                    {"change": "把主键改成字符串类型而不是整数", "how": "在 `create_collection` 中传 `id_type='string', max_length=64`。"},
                ],
                "limits": "快速建表模式最省心，但如果生产环境需要定制 HNSW/IVF 索引参数或对特定标量列建倒排索引，仍需改用显式 Schema + `prepare_index_params()` 方式。",
            },
            "delete-by-ids": {
                "title": "按主键 ID 精确删除 Milvus 集合里的向量记录",
                "goal": "当知识库里某几条文档作废或需要重做时，可以拿着它们的 `id` 列表调用 `client.delete(collection_name=..., ids=[...])` 精准移除。",
                "result_summary": "插入 3 条测试向量后按 ID 删除指定记录，核对删除生效。",
                "explain": [
                    {"target": "client.delete(collection_name=NAME, ids=[...])", "text": "直接传入主键 ID 列表就能把对应的一条或多条向量实体从集合中删掉，语法极简。"},
                    {"target": "也支持用 filter 表达式批量按条件删除", "text": "如果不知道具体 ID，只想删掉所有 `category == 'old'` 的记录，把 `ids=` 换成 `filter=\"category == 'old'\"` 即可。"},
                    {"target": "与整表删除 drop_collection 的区别", "text": "`delete()` 只删集合里的部分数据行、保留表结构和索引；`drop_collection()` 会连表带索引一起彻底抹掉。"},
                ],
                "modify": [
                    {"change": "一次批量删多条记录", "how": "把 `ids=[2]` 扩成 `ids=[1, 2]`。"},
                    {"change": "按业务标签条件批量清理旧数据", "how": "改为 `client.delete(collection_name=NAME, filter=\"status == 'expired'\")`（注意字符串值用单引号包住）。"},
                ],
                "limits": "在分布式 Milvus 集群里，刚删除完立刻查询可能存在极短的最终一致性延迟；大规模高频删改场景建议优先设计分区（Partition）按分区整批卸载。",
            },
            "drop-collection": {
                "title": "用 drop_collection 彻底删除整张集合并释放空间",
                "goal": "更换了不同维度的嵌入模型、或者跑完临时实验要清理现场时，调用 `client.drop_collection(NAME)` 就能把整个集合连同里面的所有向量和索引一并删除干净。",
                "result_summary": "创建临时集合 `gallery_drop` 后执行 `drop_collection`，验证集合已彻底移除。",
                "explain": [
                    {"target": "client.drop_collection(NAME)", "text": "相当于 SQL 里的 `DROP TABLE`：整张集合的数据、Schema 和向量索引全部清空，不可恢复。"},
                    {"target": "配合 has_collection 做安全防错", "text": "先判断 `if client.has_collection(NAME):` 再删除，避免删一个不存在的集合时抛异常中断脚本。"},
                    {"target": "换 Embedding 模型时的标准起手式", "text": "向量维度变了没法原地改表，最稳的流程就是 `drop_collection` 旧表再按新维度 `create_collection`。"},
                ],
                "modify": [
                    {"change": "批量清理所有以 `tmp_` 开头的临时测试集合", "how": "遍历 `for name in client.list_collections(): if name.startswith('tmp_'): client.drop_collection(name)`。"},
                    {"change": "删完后确认集合列表中已无残留", "how": "补一句 `assert not client.has_collection(NAME)`。"},
                ],
                "limits": "`drop_collection` 没有回收站和事务回滚，生产环境执行前务必二次确认集合名，切勿误删线上业务集合。",
            },
            "insert-vectors": {
                "title": "用 client.insert 批量写入“向量 + 业务属性字典”行数据",
                "goal": "新版 `MilvusClient` 的写入体验非常像写 JSON 列表：每一条记录就是一个普通 Python 字典（至少包含 `id` 和 `vector`，其他任意业务属性如 `color`、`text` 随便往里加），整批丢给 `client.insert` 即可入库。",
                "result_summary": "把多条带标量字段的 4 维向量字典批量插入 `gallery_insert` 集合，并确认成功插入条数。",
                "explain": [
                    {"target": "data=[{'id': 1, 'vector': [...], 'color': 'red'}, ...]", "text": "行式字典列表极其直观，不再需要像老版本那样把所有 ID 拆一个列表、所有向量拆一个列表、所有标签再拆一个列表。"},
                    {"target": "动态字段自动接住额外属性", "text": "快速建表默认开启动态字段，字典里除了 `id` 和 `vector` 之外的业务字段会自动存下来，后面都能拿来做 `filter` 过滤和展示。"},
                    {"target": "需要“存在就覆盖”时改用 upsert", "text": "如果重复写入相同 `id`，`insert` 可能会产生重复或报错；改用 `client.upsert(collection_name=..., data=...)` 就能安全覆盖旧记录。"},
                ],
                "modify": [
                    {"change": "把插入改写成幂等的覆盖更新", "how": "把 `client.insert(...)` 替换成 `client.upsert(...)`。"},
                    {"change": "往每条记录里加上原始文档正文和来源文件名", "how": "在字典里直接追加 `'text': '段落原文', 'source': 'faq.md'` 即可。"},
                ],
                "limits": "每条记录的 `vector` 长度必须严格等于建集合时的 `dimension`；超大规模导入（几十万条以上）应按每批 1000–5000 条分批插入，避免单次请求体超过 gRPC 大小限制。",
            },
            "list-describe-collections": {
                "title": "列出库里所有集合，并用 describe_collection 查看详细表结构",
                "goal": "接手一个已有的 Milvus 数据库或排查字段名写错时，第一步就是看“里面有哪些集合”以及“这张集合的向量是几维、主键叫啥”。用 `list_collections()` 和 `describe_collection()` 两行就能摸清全貌。",
                "result_summary": "创建 8 维集合 `gallery_desc`，列出全部集合名并打印它的详细 Schema 描述字典。",
                "explain": [
                    {"target": "client.list_collections()", "text": "返回当前库里全部集合名称的字符串列表，方便运维盘点或写自动化清理脚本。"},
                    {"target": "client.describe_collection(NAME)", "text": "返回包含 `fields`（各列名称、数据类型、向量维度）、`enable_dynamic_field`（是否支持动态属性）等完整元数据字典。"},
                    {"target": "排查报错的利器", "text": "遇到“字段不存在”或“向量维度不匹配”报错时，打印一次 `describe_collection` 就能一眼定位偏差。"},
                ],
                "modify": [
                    {"change": "同时查看集合当前的统计行数", "how": "调用 `client.get_collection_stats(NAME)` 获取 `row_count`。"},
                    {"change": "只提取集合里的所有列名打印", "how": "写成 `[f['name'] for f in client.describe_collection(NAME)['fields']]`。"},
                ],
                "limits": "`describe_collection` 展示的是表结构定义，不包含具体向量数据行；且在 Milvus 分布式服务里，多数据库（Database）环境下只列出当前选中库内的集合。",
            },
            "query-filter-expr": {
                "title": "不用向量相似度，直接用 filter 表达式按条件精准查标量数据（client.query）",
                "goal": "在 Milvus 里，**`search`** 是“拿一条向量找最相近的”，而 **`query`** 是“像 SQL 的 `WHERE` 一样按精确属性条件捞数据”（比如查出所有 `color == 'red'` 或 `id in [1, 2]` 的记录）。本案例演示 `query` + `filter` 表达式的写法。",
                "result_summary": "通过 `filter` 条件表达式精准查出满足标量条件的记录，并只返回指定输出列。",
                "explain": [
                    {"target": "client.query(collection_name=NAME, filter=..., output_fields=[...])", "text": "无需传入任何查询向量，直接用类似 Python/SQL 的过滤表达式（如 `color == 'red'`、`price > 50`）精准筛选记录。"},
                    {"target": "output_fields=['id', 'color'] 控制返回列", "text": "只拉取你真正要展示的业务字段，不把庞大的 `vector` 列一起拉回来，既省流量又让结果字典干净清爽。"},
                    {"target": "和 search 配合的常见用法", "text": "同样的 `filter` 表达式语法也可以直接传给 `client.search(..., filter=...)`，实现“先按属性过滤，再按向量相似度排序”的混合检索！"},
                ],
                "modify": [
                    {"change": "组合多个条件（比如红色且编号大于 1）", "how": "把 `filter` 写成 `\"color == 'red' and id > 1\"`。"},
                    {"change": "限制最多返回 10 条结果防止一次拉太多", "how": "在 `client.query(...)` 里传 `limit=10`。"},
                ],
                "limits": "注意 `filter` 表达式里的字符串值必须用引号包起来（如 `\"lang == 'zh'\"`），漏写引号会报表达式语法错误；查询超大量数据时建议配 `limit` 分页。",
            },
            "search-vectors": {
                "title": "用 client.search 做向量近邻检索，按相似度找出最匹配的 Top-2",
                "goal": "这是向量数据库最核心的能力：把用户提问转成向量后交给 `client.search`，毫秒级从海量向量里挑出最相近的 Top-K 条记录，顺带把它们的原始业务字段一起带回来。",
                "result_summary": "向 4 维余弦集合传入查询向量并设置 `limit=2`，按相似度从高到低返回最接近的两条结果。",
                "explain": [
                    {"target": "data=[[...]] 支持一次批量搜多条查询向量", "text": "注意 `data` 是二维列表（外层是查询条数，内层是每条查询向量），因此返回结果也是两层列表，取第一条查询的命中清单用 `res[0]`。"},
                    {"target": "limit=2 与 output_fields=[...]", "text": "`limit` 指定取前 K 条最相似结果；务必加上 `output_fields` 列出你想拿回来的业务字段（如 `['text', 'source']`），否则默认只返回 `id` 和 `distance`。"},
                    {"target": "看懂 distance 数值方向", "text": "在 `COSINE` 度量下分数越接近 1 越相似；在 `L2` 欧氏距离下数值越接近 0 越相似——根据你建表时的 `metric_type` 判读即可。"},
                ],
                "modify": [
                    {"change": "搜索时只查特定分类（带标量过滤的向量搜索）", "how": "在 `client.search(...)` 里加一个参数 `filter=\"category == 'tech'\"`。"},
                    {"change": "把返回结果解包打印每条的 ID、分数和文本", "how": "遍历 `for hit in res[0]: print(hit['id'], hit['distance'], hit['entity'])`。"},
                ],
                "limits": "查询向量维度必须与集合完全一致；如在未装 `milvus-lite` 的环境下运行，需先通过 Docker 启动独立 Milvus 服务并指向其 `uri`。",
            },
        },
    },
    "rag-vector/sentence-transformers": {
        "taxonomy": [
            {
                "id": "embed",
                "name": "把句子变成语义向量（基础编码）",
                "description": "用开源本地模型把文本编成浮点向量数组，掌握批量编码加速、L2 归一化以及强制在 CPU 上稳定运行。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["basic", "单句/多句基础编码"],
                    ["batch", "批处理与长度归一化"],
                    ["device", "指定 CPU 运行不爆显存"],
                ],
            },
            {
                "id": "similarity-search",
                "name": "算两句话有多像 & 本地语义搜索",
                "description": "直接用余弦相似度比较近义句和无关句，并在小语料库上零向量库实现 Top-K 语义检索和查询前缀技巧。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["sim", "计算两句相似度"],
                    ["search", "小语料 Top-K 语义检索"],
                ],
            },
            {
                "id": "multilingual-rerank",
                "name": "中英跨语言理解与精排提准（Rerank）",
                "description": "用多语言模型打通中英文语义检索，并用 `CrossEncoder` 对初筛候选做二次精细重排大幅提升准确率。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["multi", "中英跨语言语义匹配"],
                    ["rerank", "CrossEncoder 二次精排"],
                ],
            },
        ],
        "cases": {
            "batch-encode-normalize": {
                "title": "批量编码 20 条句子并做 L2 归一化（让点积直接等于余弦相似度）",
                "goal": "给几万条文档算向量时，一条条调 `encode()` 很慢，一次性全塞进去又可能撑爆内存。设置合适的 `batch_size=8` 分批加速，同时打开 `normalize_embeddings=True` 把每条向量长度统一缩成 1，之后算相似度只需做最快的矩阵点乘！",
                "result_summary": "按每批 8 条编码 20 句话，输出形状 `(20, 384)`，且每条向量的 L2 模长均精确等于 `1.0`。",
                "explain": [
                    {"target": "batch_size=8 分批平衡速度与内存", "text": "一次喂给模型 8 句话并行算（GPU 上可调到 64/128），比单条循环快数倍，又能把内存峰值稳稳压住。"},
                    {"target": "normalize_embeddings=True（L2 单位长度归一化）", "text": "把每个向量的长度缩放到 1.0；归一化之后，“点积（dot product）”在数学上严格等于“余弦相似度”，既省算力又适配绝大多数向量库（FAISS/Qdrant/Milvus）。"},
                    {"target": "show_progress_bar=False 安静脚本输出", "text": "写后端服务或日志脚本时关掉进度条，避免终端日志被一堆 `tqdm` 刷新符刷花。"},
                ],
                "modify": [
                    {"change": "在 Mac Apple Silicon（M1–M4）上开启 GPU 加速编码", "how": "把 `device='cpu'` 改成 `device='mps'`，千条以上文本编码速度可提升数倍。"},
                    {"change": "把编码好的向量矩阵直接存盘成 `.npy` 供下次秒读", "how": "加上 `np.save('embeddings.npy', emb)`，下次直接 `np.load('embeddings.npy')`。"},
                ],
                "limits": "首次运行需要联网从 Hugging Face 下载约 90 MB 模型权重并缓存到本地；后续运行即可完全离线秒开。",
            },
            "cosine-similarity-pairs": {
                "title": "计算两句话的余弦相似度：验证“近义句得分远高于无关句”",
                "goal": "向量检索背后的原理其实特别直观：意思相近的两句话（哪怕用词不完全一样），它们在空间里指的方向差不多，夹角余弦值（`cos_sim`）接近 1；风马牛不相及的两句话，得分接近 0。本案例用三句话亲眼验证这一现象。",
                "result_summary": "算出“我喜欢苹果”与“苹果是我最爱的水果”的相似度显著高于与“股市崩盘”的相似度。",
                "explain": [
                    {"target": "util.cos_sim(a, b) 一行算余弦相似度", "text": "直接接收两个句向量（甚至两组向量矩阵），返回一个相似度分数矩阵，取值范围通常在 -1 到 1 之间，越接近 1 代表语义越相近。"},
                    {"target": "语义匹配超越字面匹配", "text": "即使两句话没有完全相同的词，只要表达的核心意思接近，嵌入模型依然能给出高分——这正是语义搜索比 `Ctrl+F` 强的地方。"},
                    {"target": "批量算两两相似度矩阵", "text": "如果传入两个各含 10 句话的矩阵 `util.cos_sim(emb_a, emb_b)`，它会一步算出 `10 × 10` 的全部配对相似度。"},
                ],
                "modify": [
                    {"change": "给一组 5 句话做去重（找出相似度 > 0.85 的重复句）", "how": "对整组向量算 `sim = util.cos_sim(emb, emb)`，遍历上三角找出 `sim[i][j] > 0.85` 的句子对即可。"},
                    {"change": "换成中文句子做对比", "how": "把模型名换成支持中文的多语言模型（如 `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` 或 `BAAI/bge-small-zh-v1.5`）。"},
                ],
                "limits": "演示用的 `all-MiniLM-L6-v2` 主要是英文模型，对纯中文句子的区分度很差；处理中文请务必换用多语言或中文专用模型。",
            },
            "cross-encoder-rerank": {
                "title": "用 CrossEncoder 做“二次精排（Rerank）”，把真正相关的候选顶到第一名",
                "goal": "普通向量检索（双塔模型）把问题和文档分开各自编码，速度极快但丢失了词与词之间的细粒度交互，前 10 条里有时第 4 条才是最准的。生产级 RAG 的杀手锏是**粗排 + 精排**：先用向量捞出 Top-20，再用 `CrossEncoder` 把 `[问题, 候选]` 成对拼在一起深度打分重排！",
                "result_summary": "对关于“做意面”的 3 条候选重新打分排序，把两条意面教程排在最前、把无关的股市分析压到最后。",
                "explain": [
                    {"target": "CrossEncoder vs 普通 SentenceTransformer（双塔）", "text": "双塔模型分开编码，适合从百万文档里毫秒初筛；`CrossEncoder` 把 `[query, doc]` 拼成一对喂进注意力层逐字比对，准确度高一大截，但速度较慢，所以专门用来精排 Top-10 到 Top-50 候选。"},
                    {"target": "pairs = [[query, c] for c in cands] + model.predict(pairs)", "text": "把同一个问题和每条候选配成对，一次 `predict` 拿到每条候选的相关性实数得分，再按得分从高到低排序即可。"},
                    {"target": "RAG 提准性价比最高的升级手段", "text": "很多时候不用换更贵的大模型，只要在检索和生成之间插一个轻量 `CrossEncoder` 重排，回答准确率就能立竿见影上涨。"},
                ],
                "modify": [
                    {"change": "处理中文知识库时换成中文强重排模型", "how": "把模型名换成 `BAAI/bge-reranker-base` 或 `BAAI/bge-reranker-v2-m3`。"},
                    {"change": "按分数从高到低直接取前 2 条喂给大模型", "how": "用 `ranked = sorted(zip(scores, cands), reverse=True)[:2]` 拿到精排后的最佳片段。"},
                ],
                "limits": "`CrossEncoder` 需要对每条候选逐一联合推理，绝对不能拿它直接扫全库几万篇文档（会极慢）；正确姿势是先靠向量/BM25 初筛出 20–50 条，再交给它精排。",
            },
            "device-cpu-encode": {
                "title": "显式指定 device='cpu' 加载模型并编码，防止服务器无卡或显存冲突",
                "goal": "在没有独立显卡的笔记本、Docker 容器，或者显存已经被大模型占满的机器上跑嵌入模型时，如果放任自动选设备，有时会撞上显存不足（OOM）或驱动报错。显式传 `device='cpu'` 就能稳稳在纯 CPU 上加载并编码，轻量 MiniLM 在 CPU 上跑单句也只要几毫秒。",
                "result_summary": "确认模型参数确实加载在 `cpu` 设备上，并成功把测试文本编码成 1 维向量数组。",
                "explain": [
                    {"target": "SentenceTransformer(MODEL, device='cpu')", "text": "把模型权重明确锁定在 CPU 内存里，不碰 GPU 显存，非常适合和本机 Ollama / vLLM 共存（把宝贵显存全留给大语言模型）。"},
                    {"target": "next(model.parameters()).device 核验实际设备", "text": "通过检查模型第一个权重张量所在设备，100% 确认没有悄悄跑到其他硬件上。"},
                    {"target": "单句输入返回 1 维向量，列表输入返回 2 维矩阵", "text": "传单个字符串 `'cpu only'` 时 `v.ndim == 1`（形状 `(384,)`），传列表 `['a', 'b']` 时则是 2 维矩阵 `(2, 384)`，对接下游时注意区分维度。"},
                ],
                "modify": [
                    {"change": "根据本机硬件自动优先选 CUDA → Apple MPS → CPU", "how": "不传 `device` 参数（`SentenceTransformer(MODEL)` 会自动探测），或用 `torch.cuda.is_available()` / `torch.backends.mps.is_available()` 手动选择。"},
                    {"change": "在多核 CPU 服务器上进一步提速推理", "how": "安装 `onnxruntime` 后传 `SentenceTransformer(MODEL, backend='onnx')`，CPU 编码速度可明显提升。"},
                ],
                "limits": "纯 CPU 处理几十条到几百条文本很快，但如果需要一次性编码上百万篇长文档，仍建议租用 GPU 加速。",
            },
            "encode-basic-embeddings": {
                "title": "两行代码把文本变成稠密浮点向量（SentenceTransformer 入门）",
                "goal": "“词嵌入 / 句向量（Embedding）”听起来很玄乎，落到代码里其实就是把一句人话变成一串几百个浮点小数（比如 384 维的 NumPy 数组），让计算机能用几何距离来衡量两句话的意思有多近。本案例演示最基础的 `model.encode(...)`。",
                "result_summary": "把两句话编码成形状为 `(2, 384)`、`float32` 类型的 NumPy 向量矩阵。",
                "explain": [
                    {"target": "SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')", "text": "自动从 Hugging Face 下载并缓存业界最经典的轻量级句向量模型（仅 ~90MB，输出 384 维向量），几秒就能跑起来。"},
                    {"target": "model.encode(texts, convert_to_numpy=True)", "text": "接收句子列表，直接吐出标准二维 `numpy.ndarray`，每一行对应一句话的语义指纹，可以直接存进 ChromaDB、Qdrant、Milvus 或 NumPy 文件。"},
                    {"target": "shape=(句子数, 向量维度)", "text": "这里的 `emb.shape` 第一维是句子条数 `2`，第二维是模型固定的向量维度 `384`，跟句子长短无关——不管是 5 个字还是 100 个字，编码出来永远都是 384 维。"},
                ],
                "modify": [
                    {"change": "换用中文表现极佳的开源模型", "how": "把 `MODEL` 改成 `'BAAI/bge-small-zh-v1.5'`（512 维，轻量）或 `'BAAI/bge-m3'`（1024 维，多语言全能）。"},
                    {"change": "直接输出普通 Python 列表方便写进 JSON 或 Qdrant", "how": "对结果调用 `emb.tolist()` 即可变成纯 Python 嵌套浮点列表。"},
                ],
                "limits": "每个嵌入模型都有最大输入长度限制（`all-MiniLM-L6-v2` 约 256 个词元），超过长度的末尾文字会被静默截断，所以长文章编码前务必先做切块（Chunking）。",
            },
            "encode-prompt-query": {
                "title": "非对称检索技巧：给简短提问加上查询前缀（query:），去搜较长的知识文档",
                "goal": "实际搜索时，用户的提问通常只有几个词（“学 Python 列表”），而知识库文档却是一大段教程，这种“短问搜长文”叫**非对称检索**。很多现代嵌入模型（如 BGE、E5）要求给提问加上特定前缀（如 `query: `）而文档不加前缀，能显著拉高检索准度。",
                "result_summary": "对带 `query: ` 前缀的提问与两篇教程文档分别编码，精准把 Python 列表教程排在第一名并打印相似度分数。",
                "explain": [
                    {"target": "文档库提前编一次、查询实时编一次", "text": "生产系统里 `doc_emb` 是提前离线算好存起来的；用户来提问时只需要对短短一句 `query` 实时算一次 `q_emb`，然后立刻做向量检索。"},
                    {"target": "为什么要给查询加前缀（如 'query: ' 或 '为这个句子生成表示以用于检索相关文章：'）", "text": "对于 E5、BGE 等训练时带指令前缀的模型，加上官方约定的前缀能明确告诉模型“这是一条搜索提问而非正文段落”，召回率提升非常明显。"},
                    {"target": "util.semantic_search(q_emb, doc_emb, top_k=1)", "text": "直接在内存里完成归一化向量的 Top-K 检索，返回命中文档的原始下标 `corpus_id` 和相似度 `score`。"},
                ],
                "modify": [
                    {"change": "使用新版模型原生内置的 `prompt_name='query'` 参数", "how": "支持提示词模板的模型可以直接写 `model.encode(q, prompt_name='query')`，无需手动拼字符串前缀。"},
                    {"change": "同时搜出前 2 条相关教程并按分展示", "how": "把 `top_k=1` 改成 `top_k=2` 并遍历 `hits`。"},
                ],
                "limits": "不同嵌入模型要求的查询前缀各不相同（例如 BGE 和 E5 的前缀文案不一样，而 `all-MiniLM-L6-v2` 本身并不强依赖前缀），切换模型时务必查阅该模型的模型卡说明。",
            },
            "multilingual-similarity": {
                "title": "用多语言嵌入模型打通中英文跨语言匹配（中文问也能搜到英文文档！）",
                "goal": "很多技术文档是英文的，但用户习惯用中文提问。用普通纯英文模型算中文和英文的相似度几乎全是乱的；换上多语言模型 `paraphrase-multilingual-MiniLM-L12-v2`，它能把中英文同义句映射到同一个向量空间里，实现“中文问、搜英文文档”！",
                "result_summary": "验证中文“今天天气很好”与英文“The weather is nice today”的跨语言相似度远高于无关的英文数据库句子。",
                "explain": [
                    {"target": "paraphrase-multilingual-MiniLM-L12-v2（支持 50+ 语言）", "text": "经过多语言平行语料对齐训练，不管用中文、英文、日文还是法文说“今天天气很好”，编出来的向量在空间里都紧挨在一起。"},
                    {"target": "中英跨语言 RAG 零翻译成本", "text": "不需要先调翻译接口把用户中文问题翻成英文再去搜文档——直接把英文手册和中文提问都喂给同一个多语言嵌入模型即可一步召回。"},
                    {"target": "纯英文模型切忌直接拿来搜中文", "text": "这是新手最常踩的坑之一：拿默认英文模型搜中文知识库看似不报错，实则召回效果形同随机；凡是涉及中文，第一步就该换多语言或中文模型。"},
                ],
                "modify": [
                    {"change": "升级到中文与多语言评测榜更强的开源模型", "how": "把 `MODEL` 换成 `'BAAI/bge-m3'`（支持超长 8192 token 上下文与百种语言）。"},
                    {"change": "把中英对照的 3 句话扩展成双语 FAQ 检索库", "how": "把所有英文文档放进列表一起 `encode`，然后用中文提问调 `util.semantic_search` 直接跨语言召回。"},
                ],
                "limits": "多语言模型词表更大，体积（约 470 MB）和推理耗时会比纯英文 MiniLM 略大一些；如果业务 100% 只有纯中文，中文专用模型（如 `bge-small-zh-v1.5`）通常更轻更准。",
            },
            "semantic-search-topk": {
                "title": "不装任何向量数据库，用 util.semantic_search 几行代码实现小语料 Top-K 语义搜索",
                "goal": "如果你的知识库只有几百到几千条文本（比如个人笔记、FAQ 列表、商品标题），其实根本不用急着折腾独立向量数据库！`sentence-transformers` 自带的 `util.semantic_search` 就能在内存里毫秒级完成精确 Top-K 语义检索。",
                "result_summary": "在包含烘焙、训狗和向量数据库的 5 条语料中做语义搜索，精准把最相关的 Top-K 句子排在前面并打印相似度得分。",
                "explain": [
                    {"target": "util.semantic_search(q_emb, corpus_emb, top_k=2)", "text": "底层用高效的矩阵乘法一次性算出查询和全库所有文档的余弦相似度，并返回排名前 `top_k` 的 `[{'corpus_id': 下标, 'score': 分数}, ...]`。"},
                    {"target": "几千条数据以内，内存精确搜索又快又准", "text": "不用配索引参数、没有近似搜索的精度损失，5000 条 384 维向量只占不到 8 MB 内存，搜一次只要几毫秒。"},
                    {"target": "超过几万条再平滑升级到向量数据库", "text": "把同样的编码向量改存进 ChromaDB / Qdrant / Milvus 即可，前期用 `util.semantic_search` 做原型和离线评测效率最高。"},
                ],
                "modify": [
                    {"change": "一次同时搜索多个问题（批量检索）", "how": "把 `queries = ['q1', 'q2']` 列表传给 `encode`，`util.semantic_search` 返回的列表里第 0 项对应 `q1` 的命中、第 1 项对应 `q2` 的命中。"},
                    {"change": "结合 `normalize_embeddings=True` 进一步提速", "text": "编码语料和查询时都加上 `normalize_embeddings=True`，并传 `score_function=util.dot_score`。"},
                ],
                "limits": "`util.semantic_search` 做的是全量暴力遍历且常驻内存，不支持按元数据（如日期、权限）过滤；数据量超过数万条或需要过滤与持久化时，应换用 Qdrant / Chroma / Milvus。",
            },
        },
    },
    "rag-vector/pymupdf": {
        "taxonomy": [
            {
                "id": "open-extract",
                "name": "打开 PDF、抽纯文本与定位关键词",
                "description": "用飞快的 `PyMuPDF`（`pymupdf` / `fitz`）查看 PDF 页数信息、按页提取纯文本，以及精准找到关键字在页面上的坐标位置。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["open", "打开与看基础信息"],
                    ["text", "按页抽取纯文本"],
                    ["search", "页内搜关键字坐标"],
                ],
            },
            {
                "id": "images-write",
                "name": "导出嵌入图片与从零生成 PDF",
                "description": "把 PDF 里嵌着的高清原图无损导出成 PNG 文件，以及用几行代码从零写出一份简易 PDF。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["images", "提取页面里的嵌入图片"],
                    ["write", "从零新建简易 PDF"],
                ],
            },
            {
                "id": "metadata-structure",
                "name": "读写文档属性、书签目录与版面块结构",
                "description": "修改 PDF 标题作者属性、一键读出左侧大纲目录（TOC），以及按块区分文本段落和图片区域方便做高质量 RAG 解析。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["meta", "属性元数据与大纲目录"],
                    ["blocks", "按版面块解析图文结构"],
                ],
            },
        ],
        "cases": {
            "extract-embedded-images": {
                "title": "把 PDF 页面里嵌入的原图批量提取并保存成 PNG 图片",
                "goal": "做多模态知识库或整理产品手册时，经常需要把 PDF 里的架构图、产品照片全抠出来单独存盘（而不是截低清全屏图）。用 PyMuPDF 的 `page.get_images(full=True)` 配合 `Pixmap`，就能直接把原图导出为 PNG。",
                "result_summary": "遍历首页所有嵌入图片引用，成功把图片导出为 PNG 保存到 `fixtures/images_out` 目录。",
                "explain": [
                    {"target": "page.get_images(full=True) 拿到图片引用编号（xref）", "text": "PDF 里的图片作为独立资源对象存放，通过 `xref` 编号就能直接定位到原图，不用重新渲染整页。"},
                    {"target": "fitz.Pixmap(doc, xref) 转换并保存 PNG", "text": "如果遇到印刷常用的 CMYK 色彩空间图片，PNG 不直接支持，需先用 `fitz.Pixmap(fitz.csRGB, pix)` 转成 RGB 再 `.save(...)` 避免报错。"},
                    {"target": "区分“抽内嵌原图” vs “整页转截图”", "text": "要原图用 `get_images`；如果 PDF 里是矢量流程图想整个截下来喂给视觉大模型，则用 `page.get_pixmap(dpi=150).save('page1.png')`。"},
                ],
                "modify": [
                    {"change": "把整页 PDF（含文字和矢量图）直接渲染成高清 PNG 截图", "how": "调用 `page.get_pixmap(dpi=150).save('page_0.png')`，非常适合给多模态视觉大模型看页。"},
                    {"change": "遍历整份 PDF 全部页面导出所有图片并去重", "how": "外层加 `for page in doc:` 循环，用一个 `seen_xrefs = set()` 记录已导出的 `xref`，避免每页重复的页眉 Logo 被导出几十份。"},
                ],
                "limits": "该方法只提取 PDF 里以位图形式嵌入的图片；如果图是用 PDF 矢量线条画出来的图表，不会出现在 `get_images()` 里，需要用 `page.get_pixmap()` 整页或按区域渲染。",
            },
            "extract-text-pages": {
                "title": "按页高速抽取 PDF 纯文本（RAG 文档入库最常用起手式）",
                "goal": "PyMuPDF 底层是 C 语言写的 MuPDF 引擎，抽文本速度比纯 Python PDF 库快一个数量级，是做批量 PDF 知识库解析的首选工具之一。本案例演示逐页遍历并用 `page.get_text('text')` 拿到干净的纯文本。",
                "result_summary": "逐页提取样例 PDF 的全部纯文本内容，按页收集并确认非空。",
                "explain": [
                    {"target": "for i, page in enumerate(doc): page.get_text('text')", "text": "`doc` 对象本身可直接遍历每一页，配合 `enumerate` 顺手记住每页页码，方便后面建 RAG 索引时写入 `metadata={'page': i + 1}`。"},
                    {"target": "多种提取模式按需切换", "text": "`'text'` 出纯文本、`'blocks'` 出带坐标的段落块、`'dict'` 出包含字号字体的完整结构树——按需切换非常顺手。"},
                    {"target": "支持 sort=True 按阅读顺序重排", "text": "遇到排版顺序错乱的 PDF，可以传 `page.get_text('text', sort=True)` 按从上到下、从左到右的物理坐标重新整理文本顺序。"},
                ],
                "modify": [
                    {"change": "把整份 PDF 按页保存成带页码分隔的 Markdown 文件", "how": "拼接 `'\\n\\n'.join(f'## 第 {i+1} 页\\n\\n{t}' for i, t in enumerate(texts))` 并写入 `.md` 文件。"},
                    {"change": "用 `with fitz.open(path) as doc:` 确保自动关闭文件", "text": "把打开语句包进 `with` 块，避免批量处理几千个 PDF 时文件句柄耗尽。"},
                ],
                "limits": "`get_text()` 只能读取自带文字层的电子版 PDF；遇到纯扫描件 PDF 会返回空字符串，需先将页面渲染成图片再交给 OCR（如 `pytesseract`）或视觉大模型识别。",
            },
            "metadata-read-write": {
                "title": "读取并修改 PDF 的标题、主题、作者等文档属性（Metadata）",
                "goal": "很多程序生成的 PDF 标题属性全是空的或者写着奇怪的临时文件名，在操作系统搜索、浏览器标签页或文档管理系统里很难辨认。用 PyMuPDF 的 `doc.metadata` 和 `doc.set_metadata(...)` 就能轻松改写并另存为新文件。",
                "result_summary": "读取原 PDF 元数据，更新 `title` 和 `subject` 后另存为 `fixtures/meta_updated.pdf`，重新打开核对修改已生效。",
                "explain": [
                    {"target": "meta = dict(doc.metadata) 复制现有属性", "text": "先读取原有元数据字典（包含 `title`、`author`、`subject`、`keywords` 等标准字段），在其基础上修改，避免把原来已有的作者等信息意外清空。"},
                    {"target": "doc.set_metadata(meta) + doc.save(OUT)", "text": "写入更新后的属性字典并另存为一个新 PDF 文件；不要直接覆盖原文件路径，另存更安全（或需传 `incremental=True`）。"},
                    {"target": "重新打开验证闭环", "text": "保存关闭后再用 `fitz.open(OUT)` 读一遍，确认新的 `title` 和 `subject` 已真正写进文件头。"},
                ],
                "modify": [
                    {"change": "顺便写入作者和检索关键词", "how": "在 `meta` 字典里一并设置 `meta['author'] = '技术团队'` 和 `meta['keywords'] = 'RAG, PDF, 教程'`。"},
                    {"change": "彻底清空 PDF 里可能泄露隐私的作者/制作软件信息", "how": "调用 `doc.set_metadata({})` 即可一键抹除全部标准元数据字段。"},
                ],
                "limits": "如果 PDF 被加密锁定且设置了修改权限密码，需要先解密认证才能改写元数据并保存；此外带有数字签名的正式合同修改元数据后会导致原有签名失效。",
            },
            "open-pdf-info": {
                "title": "打开 PDF 文件并快速查看总页数、格式有效性与文档标题",
                "goal": "批量处理一堆未知来源的 PDF 之前，先做一次“体检”非常重要：确认文件没损坏、看看一共多少页、标题叫什么，再决定是整本直接抽文本还是分批处理。本案例演示 `fitz.open()` 最基础的打开与信息检查。",
                "result_summary": "打开样例 PDF，打印文件名、总页数（≥ 2）、`is_pdf=True` 以及元数据里的标题字段。",
                "explain": [
                    {"target": "import pymupdf as fitz（现代推荐导入名）", "text": "老教程常见 `import fitz`，新版官方推荐 `import pymupdf`（或 `import pymupdf as fitz` 兼容老写法），避免和同名第三方库冲突。"},
                    {"target": "doc.page_count 与 doc.is_pdf", "text": "`PyMuPDF` 不仅能开 PDF，还能开 EPUB、XPS、漫画 CBZ 等多种格式；先检查 `doc.is_pdf` 和 `doc.page_count` 可以稳妥过滤掉异常文件。"},
                    {"target": "doc.metadata.get('title') 安全取值", "text": "用 `.get()` 防止某些缺失字段返回 `KeyError`，并注意用完调用 `doc.close()`（或使用 `with fitz.open(...) as doc:`）。"},
                ],
                "modify": [
                    {"change": "检查 PDF 是否被密码加密，并用密码解锁", "how": "打开后判断 `if doc.is_encrypted: doc.authenticate('你的密码')`。"},
                    {"change": "查看第一页的页面宽高尺寸（单位为点 pt）", "how": "读取 `doc[0].rect`（例如标准 A4 约为 `595 × 842`）。"},
                ],
                "limits": "遇到严重截断或损坏的 PDF 文件时 `fitz.open()` 会直接抛出 `FileDataError`，批处理脚本里记得外层套 `try / except` 跳过坏文件并记录日志。",
            },
            "search-text-hits": {
                "title": "在 PDF 页面里搜索关键词并拿到精确位置坐标（可用于自动高亮或打码）",
                "goal": "不仅想知道某页有没有出现某个关键词（如 `VECTOR_SEARCH_TOKEN` 或合同里的身份证号），还想知道它精确印在页面的哪个矩形区域？`page.search_for(...)` 会直接返回所有命中的坐标框（`Rect`），拿到坐标就能一键画黄色高亮或盖黑框打码！",
                "result_summary": "在首页精准搜出关键词 `VECTOR_SEARCH_TOKEN` 的命中次数及每个命中的 `(x0, y0, x1, y1)` 矩形坐标。",
                "explain": [
                    {"target": "hits = page.search_for('VECTOR_SEARCH_TOKEN')", "text": "返回一个 `fitz.Rect` 矩形对象列表，每个 `Rect(x0, y0, x1, y1)` 标明了该关键词在页面上的左上角和右下角精确坐标（单位 pt）。"},
                    {"target": "拿到坐标就能直接自动高亮或脱敏打码", "text": "高亮只需 `page.add_highlight_annot(r)`；敏感信息永久涂黑打码只需 `page.add_redact_annot(r)` 再调 `page.apply_redactions()`！"},
                    {"target": "自动忽略大小写与跨行连词处理", "text": "`search_for` 默认对英文字母大小写不敏感，并能自动处理行尾换行断开的词组。"},
                ],
                "modify": [
                    {"change": "把搜到的所有关键词自动涂上黄色高亮并另存新 PDF", "how": "循环 `for r in hits: page.add_highlight_annot(r)`，然后 `doc.save('highlighted.pdf')`。"},
                    {"change": "对搜到的敏感词彻底永久涂黑脱敏（底层文字一并删掉）", "how": "循环 `for r in hits: page.add_redact_annot(r, fill=(0, 0, 0))`，最后调 `page.apply_redactions()` 再保存。"},
                ],
                "limits": "`search_for` 同样依赖 PDF 自带的文字层，纯扫描图片 PDF 搜不到任何命中；此外部分特殊自定义字体的中文 PDF 若编码映射损坏，也可能出现搜不到关键字的情况。",
            },
            "text-dict-blocks": {
                "title": "用 get_text('dict') 解析页面版面结构，精准区分文本块与图片块",
                "goal": "纯文本抽取会丢掉字号、加粗和图文排版信息，导致你分不清哪行是“大标题”、哪行是“正文”、哪里插了一张图。调用 `page.get_text('dict')` 能拿到完整的页面结构树：每个块都标明了坐标框、类型（`type=0` 文字 / `type=1` 图片）以及每段文字的字体和字号！",
                "result_summary": "解析首页 `dict` 结构树，分别统计出 `type=0` 的文本块数量和 `type=1` 的图片块数量。",
                "explain": [
                    {"target": "type == 0（文本块）vs type == 1（图片块）", "text": "`d['blocks']` 按版面区域拆成一个个块：文本块里层层嵌套着 `lines → spans`（包含 `text`、`size` 字号、`font` 字体、`color` 颜色），图片块里则带着图片坐标和宽高。"},
                    {"target": "做高质量 RAG 标题识别与去页眉页脚的利器", "text": "有了字号 `size` 和纵坐标 `bbox[1]`，你可以轻松识别“字号 > 16 的是章节标题”，并把“紧贴页面最顶部/最底部的页眉页脚块”全部剔除干净！"},
                    {"target": "bbox 坐标还原多栏论文阅读顺序", "text": "面对双栏学术论文，根据每个文本块的 `bbox` 横纵坐标先读左栏再读右栏，就不会出现左右两栏文字串行混在一起的乱码感。"},
                ],
                "modify": [
                    {"change": "筛选出本页字号 ≥ 14 的大标题文字", "how": "遍历文本块的 `lines` 和 `spans`，收集满足 `span['size'] >= 14` 的 `span['text']`。"},
                    {"change": "过滤掉页面顶部 50pt 和底部 50pt 的页眉页脚", "how": "只保留 `50 < b['bbox'][1] < page.rect.height - 50` 的文本块。"},
                ],
                "limits": "`get_text('dict')` 返回的嵌套字典在图文密集页面上体积较大（尤其当图片块内含原始字节时）；如果只需要文本块坐标和纯文字，改用更轻量的 `page.get_text('blocks')` 速度更快。",
            },
            "toc-outline": {
                "title": "一键读取 PDF 左侧书签大纲目录（TOC），实现按章节精准切分",
                "goal": "拿到一本几百页的技术手册或财报要做知识库切分时，与其盲目按每 500 字一刀切，不如先看看它自带的“书签目录（Table of Contents）”！用 `doc.get_toc()` 一行就能拿到所有章节的层级、标题和起始页码，按章节切分语义完整得多。",
                "result_summary": "读取样例 PDF 的书签目录列表，返回 `[层级, 标题, 页码]` 结构并验证首条目录为 `Intro`。",
                "explain": [
                    {"target": "doc.get_toc() 返回 [level, title, page] 列表", "text": "每一项是一个三元素列表：`level` 是目录层级（1 表示一级章、2 表示二级节），`title` 是章节名，`page` 是对应页码（注意这里是人类习惯的从 1 开始计页！）。"},
                    {"target": "按目录页码范围切分文档（Chapter-aware Chunking）", "text": "相邻两条目录的页码区间就是整章正文所在页，把章节名顺手写进每块文档的 `metadata['section']`，RAG 检索和引用体验直接上一个台阶。"},
                    {"target": "也可以反过来给没目录的 PDF 写入书签", "text": "用 `doc.set_toc([[1, '第一章', 1], [1, '第二章', 5]])` 就能给自建 PDF 加上左侧可点击跳转的目录树。"},
                ],
                "modify": [
                    {"change": "带缩进把整本书的目录树漂亮地打印出来", "how": "循环 `for level, title, page in toc: print('  ' * (level - 1) + f'{title} ...... P.{page}')`。"},
                    {"change": "当 PDF 本身没嵌书签目录时做好兼容降级", "how": "先判断 `if not toc:`，为空时退回到按字号识别标题（`get_text('dict')`）或按固定页数切分。"},
                ],
                "limits": "并不是所有 PDF 都包含内嵌书签大纲——很多网页打印版或扫描版 PDF 调用 `get_toc()` 会返回空列表 `[]`，业务代码务必做好空目录兜底。",
            },
            "write-simple-pdf": {
                "title": "用 PyMuPDF 从零新建一份简易 PDF，写入文字并保存（不依赖 Word/浏览器）",
                "goal": "写测试夹具（Fixture）或者批量生成简单凭证、封面页时，不需要动用笨重的 Word 或 HTML 渲染器。用 `fitz.open()` 建一个空白文档、`new_page()` 加一页、`insert_text(...)` 写上文字再 `save()`，5 行代码就能产出一个标准 PDF。",
                "result_summary": "从零生成 `fixtures/written_simple.pdf`，在坐标 `(72, 72)` 写入 14 号英文问候语并成功落盘。",
                "explain": [
                    {"target": "doc = fitz.open() + page = doc.new_page()", "text": "不传文件路径调用 `fitz.open()` 就是新建空白 PDF；`new_page()` 默认创建一张标准 A4 尺寸（595 × 842 pt）白纸。"},
                    {"target": "page.insert_text((72, 72), '...', fontsize=14)", "text": "PDF 坐标以页面左上角为 `(0, 0)`，单位是点（1 英寸 = 72 pt），所以 `(72, 72)` 正好落在距离左、上边距各 1 英寸的标准页边距起点。"},
                    {"target": "doc.save(OUT) + doc.close()", "text": "把内存里的页面保存成真实 `.pdf` 文件并释放资源，生成的文件可被任何 PDF 阅读器直接打开。"},
                ],
                "modify": [
                    {"change": "写入中文文字（解决默认字体不支持中文的问题）", "how": "内置基础英文字体不含汉字，写中文需指定系统支持中文的字体文件或内置 CJK 字体，如 `page.insert_text((72, 72), '你好 PDF', fontname='china-s', fontsize=14)`（或传入 `fontfile='/System/Library/Fonts/PingFang.ttc'`）。"},
                    {"change": "在矩形框内自动换行排版一大段文字", "how": "把 `insert_text` 换成 `page.insert_textbox(fitz.Rect(72, 72, 520, 400), long_text, fontsize=12)`，超宽会自动折行。"},
                ],
                "limits": "PyMuPDF 非常适合生成简单页面、加水印、合并拆分页和做测试夹具；如果要做复杂多页精美图文排版的商业报告或简历，改用 WeasyPrint（HTML→PDF）或 ReportLab / LaTeX 更省心。",
            },
        },
    },
}


def main():
    py = sys.executable
    for rel_dir, spec in UPDATES.items():
        d = ROOT / rel_dir
        (d / "content/taxonomy.json").write_text(
            json.dumps(spec["taxonomy"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        updated = 0
        for cid, patch in spec["cases"].items():
            cf = d / "content/cases" / f"{cid}.json"
            obj = json.loads(cf.read_text(encoding="utf-8"))
            obj["title"] = patch["title"]
            obj["goal"] = patch["goal"]
            obj["result"]["summary"] = patch["result_summary"]
            obj["explain"] = patch["explain"]
            obj["modify"] = patch["modify"]
            obj["limits"] = patch["limits"]
            cf.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            updated += 1
        r = subprocess.run([py, "scripts/build_content.py"], cwd=d, capture_output=True, text=True)
        print(f"{rel_dir}: updated={updated}, rc={r.returncode}, {(r.stdout or r.stderr).strip()}")
        assert r.returncode == 0
    p2 = subprocess.run([py, "scripts/prepare_pages.py"], cwd=ROOT, capture_output=True, text=True)
    print("prepare_pages:", p2.returncode, (p2.stdout or p2.stderr).strip())
    assert p2.returncode == 0


if __name__ == "__main__":
    main()

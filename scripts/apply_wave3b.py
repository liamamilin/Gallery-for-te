#!/usr/bin/env python3
"""Wave 3B content upgrade: transformers, datasets, tokenizers, safetensors, accelerate (5 pkgs / 41 cases)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "model-loading-training/transformers": {
        "taxonomy": [
            {
                "id": "tok",
                "name": "把文字切词并编码成数字",
                "description": "用本地词表构造分词器（Tokenizer），把单条或多条句子转成模型能读懂的编号与长度对齐矩阵。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["basic", "单句切词编码"],
                    ["pad", "批量补齐长度"],
                ],
            },
            {
                "id": "model",
                "name": "本地建小模型、推理、生成与存档",
                "description": "不联网下载大模型，直接用配置（Config）建出微型 BERT/GPT-2，跑通前向计算、文本续写和本地保存读取。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["config", "按配置建小模型"],
                    ["forward", "分类打分输出"],
                    ["gen", "贪心续写生成"],
                    ["save", "本地保存与读取"],
                ],
            },
            {
                "id": "pipe",
                "name": "开箱即用流水线与句向量提取",
                "description": "调用高层 pipeline 一步完成情感判断（含离线跳过保护），或手工对隐藏层做平均池化提取句子向量。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["sentiment", "情感分析流水线"],
                    ["feat", "手工提取句向量"],
                ],
            },
        ],
        "cases": {
            "tokenizer-encode-plus": {
                "title": "用本地词表把句子编成数字编号（BertTokenizerFast）",
                "goal": "不依赖联网下载，自己写一份迷你词表文件（vocab.txt），初始化快速版 BERT 分词器并把英文句子转换成数字编号列表（input_ids）。",
                "result_summary": "成功打印非空的 input_ids 编号列表并通过长度断言，证明离线本地词表可直接驱动分词器。",
                "explain": [
                    "先在临时目录里写出包含 5 个特殊符号（[PAD]、[UNK]、[CLS]、[SEP]、[MASK]）和 3 个普通词的 vocab.txt：BERT 分词器依赖这些保留符号做补齐、未知词兜底和句首句尾标记。",
                    "用 BertTokenizerFast(vocab_file=..., do_lower_case=True) 加载词表：Fast 版本底层是 Rust 实现，切词速度远快于纯 Python 版，do_lower_case=True 会自动把大写字母转成小写再查表。",
                    "调用 tok('hello world') 后读取返回字典里的 input_ids：分词器会自动在句首补 [CLS]、句尾补 [SEP]，再把每个词查表映射成整数编号，方便直接喂给神经网络。",
                ],
                "modify": [
                    "把 do_lower_case=True 改成 False 并传入 'Hello World'，观察因为大小写不匹配而回退成 [UNK] 未知词编号的效果。",
                    "传入 return_offsets_mapping=True 或打印 tok.convert_ids_to_tokens(enc['input_ids'])，直观核对每个编号分别对应哪个切词片段。",
                ],
                "limits": "示例中自建的 8 词词表仅用于离线演示 API 流程，编号空间与官方预训练权重完全不对应，正式任务请加载与模型配套的预训练分词器。",
            },
            "batch-padding-tensors": {
                "title": "把长短不一的多条句子补齐成统一张量（padding）",
                "goal": "同时把一短一长两条句子送进分词器，自动在短句末尾补齐占位符，输出可直接送进 PyTorch 模型的矩形张量（Tensor）和注意力掩码。",
                "result_summary": "输出 batch['input_ids'] 形状为 [2, 6]（2 条样本），且 attention_mask 与 input_ids 形状完全一致。",
                "explain": [
                    "向 tok(['a b', 'a b c d'], padding=True, return_tensors='pt') 同时传入两条长度不同的句子：神经网络按批次（batch）并行计算时，要求每条样本列数一致，padding=True 会按本批最长句自动补 [PAD]。",
                    "return_tensors='pt' 直接把 Python 列表转成 PyTorch 的二维张量，省去手动 torch.tensor(...) 的转换步骤。",
                    "断言 batch['input_ids'].shape == batch['attention_mask'].shape：attention_mask 用 1 标记真实词、用 0 标记补出来的 [PAD]，模型读到 0 就知道不需要关注这些占位符。",
                ],
                "modify": [
                    "把 padding=True 改成 padding='max_length', max_length=16, truncation=True，将所有批次统一固定成 16 列，超长句自动截断。",
                    "改传 return_tensors='np' 生成 NumPy 数组，用于 ONNX Runtime 或非 PyTorch 推理引擎的输入准备。",
                ],
                "limits": "本例只演示小词表与短句补齐；如果批次里有一条极长文本而其余都很短，直接 padding=True 会产生大量无效计算，实际训练通常配合动态分桶或 truncation 截断。",
            },
            "config-tiny-model": {
                "title": "不下载权重，用配置直接搭一个微型 BERT 模型",
                "goal": "通过自定义 BertConfig 把词表大小、隐藏层维度和层数大幅缩小，离线实例化 BertModel 并完成一次无梯度前向推理，检查输出特征维度。",
                "result_summary": "输入形状 [1, 4] 的随机词编号后，成功输出形状为 [1, 4, 32] 的 last_hidden_state 隐藏特征张量。",
                "explain": [
                    "用 BertConfig(vocab_size=100, hidden_size=32, num_hidden_layers=2, num_attention_heads=4, ...) 构造迷你架构：只要 hidden_size 能被注意力头数 num_attention_heads 整除，就能秒级搭出完整结构的真实 BERT，无需下载几百 MB 权重。",
                    "实例化后立刻调用 model.eval() 并用 with torch.no_grad(): 包裹前向计算：eval() 会关闭 Dropout 随机失活保证结果稳定，no_grad() 不记录反向传播计算图以省内存、提速度。",
                    "输入形状为 (1, 4) 的整数编号，输出 out.last_hidden_state 形状为 [1, 4, 32]：代表 1 条句子里的 4 个位置各自得到了一个 32 维上下文向量。",
                ],
                "modify": [
                    "在 forward 调用时加上 output_hidden_states=True 或 output_attentions=True，查看每一层的中间特征与注意力权重矩阵。",
                    "将这套微型 Config 放进单元测试或 CI 流水线里，用来离线验证自定义训练循环、损失函数和保存逻辑是否正确。",
                ],
                "limits": "从 Config 新建的模型权重是随机初始化的，只具备正确的网络结构与张量维度，不具备任何语言理解能力；做真实任务需通过 from_pretrained 加载预训练权重。",
            },
            "model-forward-logits": {
                "title": "用序列分类模型算出每个类别的原始得分（logits）",
                "goal": "使用带分类头的 BertForSequenceClassification 迷你配置，输入 2 条样本，获取每个样本在 3 个候选类别上的未归一化打分（logits）。",
                "result_summary": "输入 2 条长度为 5 的序列，成功输出形状为 [2, 3] 的分类 logits 矩阵。",
                "explain": [
                    "在 BertConfig 中显式设置 num_labels=3 并传给 BertForSequenceClassification：框架会在基础 BERT 编码器顶部自动接一层线性分类头，把隐藏向量投影到 3 个类别分数。",
                    "构造形状为 (2, 5) 的随机词编号张量喂给 model(input_ids=ids)，取出返回对象里的 .logits：logits 是还没经过 Softmax 转换的原始分数，数值越大代表模型越倾向该类别。",
                    "验证 logits.shape == torch.Size([2, 3])：第 0 维对应批次大小 2，第 1 维对应类别数 3，可直接配合 argmax 取预测类别或传给交叉熵损失计算训练误差。",
                ],
                "modify": [
                    "在 model(input_ids=ids, labels=torch.tensor([0, 2])) 中一并传入真实标签，模型内部会自动计算并返回交叉熵损失 out.loss。",
                    "对 logits 调用 torch.softmax(logits, dim=-1)，把原始分数转成加起来等于 100% 的各类别预测概率。",
                ],
                "limits": "示例未传入 attention_mask 且使用随机权重，因此输出的分数没有语义意义；真实文本长度不一时务必同时传入 attention_mask，否则补齐位会影响池化结果。",
            },
            "generate-greedy-tiny": {
                "title": "用微型 GPT-2 做贪心续写生成（generate）",
                "goal": "离线构造一个小尺寸 GPT2LMHeadModel，给定长度为 3 的起始词编号，使用贪心解码（每次选概率最高词）向后续写 5 个新词编号。",
                "result_summary": "输入长度 3、输出长度 8（3 + 5），验证了自回归生成接口的端到端流程。",
                "explain": [
                    "用 GPT2Config(vocab_size=100, n_embd=64, n_layer=2, n_head=4, n_positions=64) 创建语言模型配置并初始化 GPT2LMHeadModel：该类自带语言建模头，能把隐藏状态映射回词表概率分布。",
                    "调用 model.generate(ids, max_new_tokens=5, do_sample=False)：max_new_tokens=5 严格限制只新生成 5 个词，do_sample=False 关闭随机采样，采用确定性的贪心策略（每次挑得分最高的下一个词）。",
                    "断言 out.shape[1] == ids.shape[1] + 5：generate 返回的结果会把原始提示词和后续生成的词拼在同一条序列里，因此总长度正好增加 5。",
                ],
                "modify": [
                    "把 do_sample=False 改成 do_sample=True, temperature=0.8, top_p=0.9，开启核采样（Nucleus Sampling）体验更丰富的随机生成结果。",
                    "设置 eos_token_id 与 pad_token_id，让模型在生成结束符时提前停下，并消除未配置 pad_token_id 时的控制台提示。",
                ],
                "limits": "随机初始化的小模型生成的只是无语义的词编号；在真实大模型上用 generate 时，还需结合 Tokenizer 的 decode 把编号还原成可读文本并注意显存占用。",
            },
            "save-pretrained-local": {
                "title": "把模型完整保存到本地目录再重新读回（save_pretrained）",
                "goal": "将本地构造的 BertModel 保存到临时文件夹，再用 from_pretrained 从该文件夹重新加载，逐元素比对词嵌入权重确认无损往返。",
                "result_summary": "打印 equal=True，证明重新加载后的模型词嵌入权重与保存前完全一致。",
                "explain": [
                    "调用 m.save_pretrained(td)：不仅会把模型参数写成权重文件（默认 safetensors 格式），还会同步写出 config.json 结构配置文件，确保加载方无需手写模型超参数。",
                    "用 BertModel.from_pretrained(td) 指向同一本地目录即可完整还原网络架构和全部参数，与从 Hugging Face 线上仓库加载的写法完全一致。",
                    "用 torch.equal(m.embeddings.word_embeddings.weight, m2.embeddings.word_embeddings.weight) 做逐位精确比对，验证保存与读取过程没有发生精度丢失或参数错位。",
                ],
                "modify": [
                    "把临时目录换成长久保存的项目路径（如 ./checkpoints/v1），并同时调用 tokenizer.save_pretrained('./checkpoints/v1')，把分词器和模型打包放在一起方便交付。",
                    "在 save_pretrained 中传入 max_shard_size='500MB'，体验大模型自动按大小切分成多个分片文件保存的能力。",
                ],
                "limits": "目标目录必须具有写权限和足够磁盘空间；save_pretrained 只保存模型结构和权重，不包含优化器状态（如 Adam 动量），若要断点续训需另存优化器或使用 Trainer/Accelerate。",
            },
            "pipeline-sentiment-download": {
                "title": "用 pipeline 一行做情感分析（含无网优雅跳过）",
                "goal": "演示高层 pipeline('sentiment-analysis') 的标准调用方式，同时在离线或未缓存模型时捕获异常并优雅跳过，避免示例脚本因网络环境报错中断。",
                "result_summary": "若本地已有模型缓存或可联网则输出情感标签与置信度；否则打印 SKIP_EXTERNAL 说明原因并正常结束。",
                "explain": [
                    "先检查环境变量 GALLERY_SKIP_DOWNLOAD == '1'：在离线评测或批量跑本地用例时，可主动跳过需要拉取远程大文件的步骤。",
                    "正常路径下用 pipeline('sentiment-analysis', model='distilbert-base-uncased-finetuned-sst-2-english') 一步串联分词、模型前向与结果解码，直接把英文句子转成带 label 和 score 的字典列表。",
                    "外层用 try/except 捕获网络超时、代理受限或本地无缓存等异常并打印 SKIP_EXTERNAL：这种写法既保留了真实的生产调用代码，又能诚实汇报外部依赖状态。",
                ],
                "modify": [
                    "将 model 参数换成本地已下载好的模型目录路径，或换用支持中文的情感分类模型，即可在完全断网环境下稳定运行。",
                    "把单个字符串换成字符串列表 clf(['I love this!', 'This is terrible.'])，并传入 batch_size=8 批量分析多条评论。",
                ],
                "limits": "首次运行该模型需要访问 Hugging Face Hub 下载约 260 MB 权重文件（或提前设置镜像/本地缓存）；断网且无缓存时本示例只会走跳过分支。",
            },
            "pipeline-feature-extraction": {
                "title": "不用下载模型，手工用平均池化提取句子向量",
                "goal": "离线搭建微型 BertModel，拿到每个词的隐藏向量后结合 attention_mask 做加权平均池化（Mean Pooling），把变长句子压缩成固定维度的单条句向量。",
                "result_summary": "成功提取出形状为 [1, 32] 的定长句子向量，向量维度与模型 hidden_size=32 一致。",
                "explain": [
                    "用 BertConfig(hidden_size=32, ...) 构建小模型并调用 .eval()，在 torch.no_grad() 下把输入编号和全 1 的 attention_mask 传入，得到形状 [1, 6, 32] 的逐词隐藏状态 h。",
                    "核心公式 (h * mask.unsqueeze(-1)).sum(1) / mask.sum(1, keepdim=True) 实现了掩码平均池化：先用 mask 把补齐位置的向量乘 0 消掉，再按真实词数求平均，避免空白补齐位拉偏句向量。",
                    "最终输出形状为 [1, 32]：无论输入句子有 6 个词还是 60 个词，都能变成同样长度的 32 维向量，方便后续算余弦相似度或存入向量数据库。",
                ],
                "modify": [
                    "在得到 emb 后加上 torch.nn.functional.normalize(emb, p=2, dim=-1) 做 L2 归一化，之后直接用矩阵点积就能算出句子间的余弦相似度。",
                    "把随机初始化的 BertModel 换成预训练好的中文/多语言编码模型（如 BGE 或 MiniLM），即可用于真实的语义检索任务。",
                ],
                "limits": "随机权重得到的向量没有语义区分度；此外不同检索模型推荐的池化方式不同（有的取 [CLS] 位置，有的取 Mean Pooling），落地时需遵循对应模型的官方文档。",
            },
        },
    },
    "model-loading-training/datasets": {
        "taxonomy": [
            {
                "id": "load",
                "name": "从内存字典或本地表格建数据集",
                "description": "不联网拉取远端库，直接把 Python 字典或本地 CSV 文件变成 Hugging Face Dataset 对象。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["dict", "从字典创建"],
                    ["csv", "从本地 CSV 创建"],
                ],
            },
            {
                "id": "transform",
                "name": "清洗、变换、拼接与格式切换",
                "description": "对数据集做逐行加工（map）、按条件筛选（filter）、打乱抽样、增删改列、纵向合并，以及切换成 PyTorch 张量输出。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["map", "批量加工加列"],
                    ["filter", "按条件筛行"],
                    ["select", "打乱与抽样"],
                    ["rename", "改名与删列"],
                    ["concat", "纵向合并多表"],
                    ["format", "切 PyTorch 输出"],
                ],
            },
            {
                "id": "split",
                "name": "切分训练集与测试集",
                "description": "按比例随机拆分训练与验证/测试数据，支持固定随机种子保证每次切分可复现。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["tts", "随机划分训练测试集"],
                ],
            },
        ],
        "cases": {
            "from-dict-local": {
                "title": "用 Python 字典直接创建本地 Dataset",
                "goal": "在内存中把按列组织的 Python 字典传给 Dataset.from_dict，快速构造一份包含文本列和标签列的 3 行数据集并核对行列信息。",
                "result_summary": "成功构造 3 行 2 列（text、label）的 Dataset，长度与列名断言全部通过。",
                "explain": [
                    "Dataset.from_dict({'text': ['a', 'b', 'c'], 'label': [0, 1, 0]}) 采用列式输入：每个键是一列列名，对应的值是等长列表，底层会自动转成 Apache Arrow 列存格式。",
                    "通过 len(ds) 检查样本总数、通过 ds.column_names 检查列顺序，确认数据结构符合下游训练代码的预期。",
                    "脚本顶部内置了 _ensure_lzma_shim() 兼容垫片：部分精简版 pyenv Python 编译时缺少 _lzma 扩展，垫片可防止导入 datasets 库时直接崩溃。",
                ],
                "modify": [
                    "如果手里已经是逐行字典列表 [{'text': 'a', 'label': 0}, ...]，可改用 Dataset.from_list(rows) 直接构造，无需手动转置成列字典。",
                    "把已有 pandas DataFrame 传给 Dataset.from_pandas(df, preserve_index=False)，无缝衔接传统表格清洗流程。",
                ],
                "limits": "from_dict 需要先把数据全部放进内存，适合小中型样本或快速测试；几十 GB 以上的超大数据应改用流式读取（streaming=True）或分片 Arrow/Parquet 文件。",
            },
            "from-csv-local": {
                "title": "离线读取本地 CSV 文件并转成带正确类型的 Dataset",
                "goal": "在临时目录生成本地 CSV 表格，用标准库 csv.DictReader 离线读入后转成 Dataset，再把字符串形式的标签列转换成整数类型。",
                "result_summary": "成功读入 2 行 CSV 数据并完成 label 列类型规范化，全程不触发网络请求。",
                "explain": [
                    "在临时目录写出两行样例 CSV（含表头 text,label），再用标准库 csv.DictReader 逐行读成字典列表并交给 Dataset.from_list(rows)：完全避开压缩格式探测，在缺少 _lzma 扩展的环境也能 100% 离线跑通。",
                    "csv.DictReader 读出来的所有字段默认都是字符串，因此紧接着用 ds.map(lambda r: {'label': int(r['label'])}) 把 label 列统一转换成整数，避免后续训练报类型错。",
                    "代码注释里同时提示了标准写法 load_dataset('csv', data_files=...)：在完整编译的 Python 环境下处理大体积 CSV 时可直接用该接口享受自动类型推断和内存映射。",
                ],
                "modify": [
                    "若 CSV 使用制表符或分号分隔，可在 csv.DictReader(f, delimiter=';') 中指定分隔符，并按需把 encoding 改成 'utf-8-sig' 自动去掉 Excel 导出的 BOM 头。",
                    "在标准 Python 环境中直接改用 load_dataset('csv', data_files='data.csv', split='train')，省去手动转整型的步骤。",
                ],
                "limits": "手工 csv.DictReader + from_list 会把整个文件先读入内存，不适合单文件数 GB 的超大 CSV；大文件建议先转 Parquet 或使用 load_dataset 流式加载。",
            },
            "map-transform": {
                "title": "用 map 逐条加工数据并新增衍生列",
                "goal": "遍历数据集中的每一条样本，将 text 列文本转成全大写，作为新列 upper 追加回数据集。",
                "result_summary": "第一条样本成功新增 upper 列且值为 'HELLO'，原有 text 列保持不变。",
                "explain": [
                    "调用 ds.map(lambda r: {'upper': r['text'].upper()})：回调函数只需返回想新增或覆写的字段字典，datasets 会自动将其合并到原有列中，不需要手动复制未改动的列。",
                    "map 不会原地修改旧对象 ds，而是返回一个新数据集 ds2，方便按流水线一步步链式调试且保留原始数据快照。",
                    "验证 ds2[0]['upper'] == 'HELLO' 确认转换生效；在真实 NLP 任务里，最常见的用法就是在 map 里批量调用分词器生成 input_ids。",
                ],
                "modify": [
                    "开启批处理模式 ds.map(fn, batched=True, batch_size=1000) 并配合 num_proc=4 多进程并行，能把文本清洗和分词速度提升数倍。",
                    "如果加工后不再需要原始文本列，可直接传 remove_columns=['text'] 在一次 map 里顺手删掉旧列。",
                ],
                "limits": "datasets 默认会把 map 的中间结果缓存到磁盘（~/.cache/huggingface/datasets）；反复调试大数据集时要注意及时清理缓存或设置 load_from_cache_file=False，以免占满磁盘。",
            },
            "filter-rows": {
                "title": "用 filter 按条件筛选出符合要求的样本行",
                "goal": "从包含正负标签的 3 条样本中，按规则只保留 label 等于 1 的目标样本并核对留存结果。",
                "result_summary": "过滤后仅剩 1 条样本，且其 text 字段准确对应原表中的 'b'。",
                "explain": [
                    "ds.filter(lambda r: r['label'] == 1) 会对每一行执行布尔判断函数，返回 True 的行被保留、返回 False 的行被剔除。",
                    "与 map 一样，filter 返回新的 Dataset 对象 ds2，原始 ds 保持完整不受影响。",
                    "通过断言 len(ds2) == 1 and ds2[0]['text'] == 'b' 确认过滤条件既准确筛掉了无关行，又保留了对应行的完整字段。",
                ],
                "modify": [
                    "传入多条件组合过滤，例如同时剔除空文本和超长文本：lambda r: bool(r['text'].strip()) and len(r['text']) < 512。",
                    "对百万级数据集设置 num_proc=4 开启多进程过滤，缩短全表扫描耗时。",
                ],
                "limits": "filter 本质上必须逐行扫描全表，没有数据库索引加速；频繁按同一条件过滤大表时建议把清洗结果 save_to_disk 落盘复用。",
            },
            "select-shuffle": {
                "title": "先固定种子打乱顺序，再抽取前 N 条子集",
                "goal": "对 10 条有序样本设置固定随机种子打乱顺序，然后用 select 截取前 3 条作为小样本调试集。",
                "result_summary": "成功得到打乱后的 3 条子集，且因固定 seed=1 每次运行抽出的样本完全一致。",
                "explain": [
                    "先调用 .shuffle(seed=1)：seed 固定了随机数序列，保证今天跑和明天跑得到的打乱顺序一模一样，便于实验复现和排查问题。",
                    "紧接着链式调用 .select(range(3))：按位置索引精准切出前 3 条，不会真正复制底层全量数据，而是通过轻量索引表做视图切片。",
                    "这种 shuffle + select 组合非常适合在正式全量微调前，先抽几百条样本快速验证训练脚本能不能跑通。",
                ],
                "modify": [
                    "把 select(range(3)) 换成 select([0, 2, 4, 6]) 按指定下标挑选特定样本，或用 select(range(len(ds) - 100, len(ds))) 截取末尾 100 条。",
                    "若数据按类别排过序，先 shuffle 再切分可避免前 N 条全是同一类别导致模型学偏。",
                ],
                "limits": "shuffle 会在内存中维护一张重排索引映射表，并对硬盘随机读造成一定开销；处理超大规模流式数据时应改用带缓冲区的 IterableDataset.shuffle(buffer_size=...)。",
            },
            "rename-remove-columns": {
                "title": "整理表头：给列改名并删除不需要的旧列",
                "goal": "把样本里的 text 列重命名为模型期望的 prompt，同时删掉多余的 label 列，让数据集只保留干净的目标字段。",
                "result_summary": "整理后 ds.column_names 仅剩 ['prompt']，符合下游接口字段约定。",
                "explain": [
                    "rename_columns({'text': 'prompt'}) 接收旧名到新名的映射字典，批量修改列名而无需重写底层数据内容，执行几乎是瞬时的。",
                    "链式调用 remove_columns(['label']) 删掉不需要参与训练的辅助列，减少数据加载器（DataLoader）搬运无用字段的开销。",
                    "最后断言 ds.column_names == ['prompt']，确保喂给模型或 SFT 训练器前的字段名严丝合缝。",
                ],
                "modify": [
                    "若只想改单列名字，也可用单数形式 ds.rename_column('text', 'prompt')；若列很多只想留两列，可先算出差集再传给 remove_columns。",
                    "在多源数据拼接前先用 rename_columns 把不同来源的列名统一（如把 content/question 都改成 prompt），再执行 concatenate_datasets。",
                ],
                "limits": "这两个操作只影响返回的新对象引用，但如果把结果直接赋回原变量 ds，旧列在当前引用中就不可找回了，重要原始列建议先保留副本。",
            },
            "concatenate-datasets": {
                "title": "把多份结构一致的数据集纵向拼接成一张大表",
                "goal": "将包含 2 行数据的表 a 和包含 3 行数据的表 b 纵向合并成一个 5 行的统一数据集。",
                "result_summary": "拼接后数据集总长度为 5（2 + 3），数据顺序按传入列表依次衔接。",
                "explain": [
                    "用 Dataset.from_dict 分别创建两个都只有整数列 x 的数据集 a 和 b，模拟来自不同批次或不同文件的数据分片。",
                    "调用 concatenate_datasets([a, b]) 执行纵向拼接（类似 SQL 的 UNION ALL）：底层直接拼接 Arrow 内存块，速度极快且零拷贝开销低。",
                    "断言 len(ds) == 5 验证所有行都已完整合入，且不会因为拼接丢失任何记录。",
                ],
                "modify": [
                    "如果需要按列横向拼接两张行数相同的表（比如把特征表和标签表拼在一起），可传入 axis=1：concatenate_datasets([feat_ds, label_ds], axis=1)。",
                    "合并多个来源的数据前，可以先给每张表用 add_column 加上 source 来源标记列，方便后续按来源排查脏数据。",
                ],
                "limits": "纵向拼接要求所有输入数据集的列名和字段类型（schema）完全兼容；如果某张表多了一列或类型一个是 int 一个是 str，会直接报错，需先统一对齐。",
            },
            "set-format-torch": {
                "title": "一键切换数据集输出为 PyTorch 张量（set_format）",
                "goal": "对包含二维浮点列表的数据集启用 torch 输出格式，让按索引取出的样本自动变成 PyTorch Tensor，省去在训练循环里手工转换。",
                "result_summary": "索引 ds[0]['x'] 返回对象的类型为 Tensor，可直接送入 PyTorch 模型计算。",
                "explain": [
                    "先构造包含二维浮点数组的普通 Dataset，默认情况下索引 ds[0]['x'] 返回的是原生 Python list。",
                    "调用 ds.set_format('torch', columns=['x'])：这是一个原地切换视图的轻量设置，不会改动底层 Arrow 数据，只是在每次读取时自动把指定列转成 torch.Tensor。",
                    "验证 isinstance(ds[0]['x'], torch.Tensor) 为真：这样数据集就能直接交给 PyTorch DataLoader 做批加载和 GPU 搬运。",
                ],
                "modify": [
                    "如果希望保留未转成张量的原始文本列（比如同时读回原始 prompt 和张量化后的 input_ids），加上 output_all_columns=True 参数。",
                    "如需恢复默认的 Python 原生类型或改成 NumPy 输出，可调用 ds.reset_format() 或 ds.set_format('numpy')。",
                ],
                "limits": "使用 'torch' 格式前提是环境已安装 PyTorch；另外不能对纯字符串列强行转 Tensor，必须用 columns 参数精确指定数值列。",
            },
            "train-test-split": {
                "title": "按比例把数据集切分成训练集和测试集",
                "goal": "把 10 条带标签样本按 8:2 比例随机划分为 train 和 test 两部分，并固定随机种子确保切分可复现。",
                "result_summary": "切分出 8 条训练样本和 2 条测试样本，封装在标准 DatasetDict 容器中。",
                "explain": [
                    "调用 ds.train_test_split(test_size=0.2, seed=0)：test_size=0.2 表示留出 20% 做测试集（也可直接传整数如 test_size=2），seed=0 保证每次运行切分结果一致。",
                    "返回值是一个 DatasetDict，包含 'train' 和 'test' 两个键，可直接用 split['train'] 和 split['test'] 分别喂给训练与评估阶段。",
                    "断言验证训练集 8 条、测试集 2 条，确认没有样本遗漏或比例计算偏差。",
                ],
                "modify": [
                    "分类任务中如果担心随机切分导致某类样本全跑进测试集，可先把 label 列转为 ClassLabel 类型，再传 stratify_by_column='label' 做分层抽样。",
                    "需要切出训练/验证/测试三份数据时，可对第一次切出的 train 再调一次 train_test_split 得到验证集。",
                ],
                "limits": "当总样本数极少或某类别只有 1 条样本时，开启分层抽样（stratify_by_column）会因无法分配到两边而报错；另外切分前若有按用户/文档分组防泄露需求，需按组切分而非直接随机行切分。",
            },
        },
    },
    "model-loading-training/tokenizers": {
        "taxonomy": [
            {
                "id": "train",
                "name": "从零训练分词器并保存复用",
                "description": "用自己的语料从头训练 BPE 子词分词器（Tokenizer），并导出成单个 JSON 文件随时加载复用。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["bpe", "从语料训练 BPE"],
                    ["save", "保存与加载 JSON"],
                ],
            },
            {
                "id": "encode",
                "name": "编码、解码、对齐与词表检查",
                "description": "掌握单句编解码、批量高速编码、自动截断与补齐、特殊符号互查、原文字符区间对齐（offsets）以及词表规模查看。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["ids", "单句编码与解码"],
                    ["batch", "多句批量编码"],
                    ["trunc", "统一长度截断补齐"],
                    ["special", "特殊符号编号互查"],
                    ["offset", "对齐原文字符位置"],
                    ["vocab", "查看词表大小"],
                ],
            },
        ],
        "cases": {
            "bpe-train-from-iterator": {
                "title": "用内存语料迭代器从零训练一个 BPE 分词器",
                "goal": "不依赖外部文件，把 50 条样例句子作为内存迭代器喂给 BpeTrainer，从头训练出支持未知词兜底和特殊符号的 BPE 子词分词器。",
                "result_summary": "训练完成并用新分词器编码 'hello world'，成功产出非空的整数编号列表。",
                "explain": [
                    "先组装分词器骨架：Tokenizer(BPE(unk_token='[UNK]')) 指定字节对编码算法和未知词兜底符号，tok.pre_tokenizer = Whitespace() 先按空格把句子拆成粗词，避免跨词合并。",
                    "配置 BpeTrainer(vocab_size=100, special_tokens=[...]) 设定目标词表上限和保留符号，然后调用 tok.train_from_iterator(corpus, trainer=trainer) 直接从 Python 生成器/列表里边读边统计词频合并。",
                    "训练完毕立即执行 tok.encode('hello world').ids 并断言非空，验证新词表已经可以正常工作。",
                ],
                "modify": [
                    "把 Whitespace() 换成 ByteLevel(add_prefix_space=False)（GPT 系列常用）或 Metaspace()（SentencePiece 风格），以支持中文等不靠空格分词的语言。",
                    "把内存列表换成逐行读大文件的 Python 生成器，并传入 length=总行数，即可在低内存占用下训练上百万行语料。",
                ],
                "limits": "示例里的 50 条重复短句只是玩具语料，训练出的词表只能覆盖演示词汇；真实业务训练通常需要数万到数百万条领域文本，且词表大小常设在 32,000～128,000 之间。",
            },
            "save-load-tokenizer": {
                "title": "把训练好的分词器保存成单个 JSON 文件再加载",
                "goal": "将刚训练好的 BPE 分词器通过 tok.save 导出成一个独立 JSON 文件，再用 Tokenizer.from_file 读回，验证两次编码结果分毫不差。",
                "result_summary": "打印 equal=True，保存前与重新加载后的分词器对同一句子的编码编号完全一致。",
                "explain": [
                    "辅助函数 build() 封装了 BPE 分词器的初始化与训练过程，产出带 [UNK] 和 [PAD] 特殊符号的完整实例。",
                    "调用 tok.save(str(path))：Hugging Face tokenizers 会把归一化器、预分词器、BPE 合并规则、词表和特殊符号配置全部打包进一个 tok.json 文件，分发和版本管理极方便。",
                    "用 Tokenizer.from_file(str(path)) 读回新实例 tok2，分别编码 'alpha beta' 并断言 a == b，确保持久化往返零偏差。",
                ],
                "modify": [
                    "把导出的 tok.json 传给 transformers 里的 PreTrainedTokenizerFast(tokenizer_file='tok.json', pad_token='[PAD]')，无缝接入 Transformers 模型生态。",
                    "在 tok.save(str(path), pretty=True) 加上格式化参数，方便在代码评审时直接肉眼检查 JSON 里的配置项。",
                ],
                "limits": "如果在训练之后又手动调用过 add_special_tokens 或修改了截断/填充设置，必须重新 save 才能把最新配置写进 JSON 文件。",
            },
            "encode-decode-ids": {
                "title": "文本转编号再还原回文字（encode / decode）",
                "goal": "把英文短句先编码成整数编号列表（ids），再把这串编号解码回可读文本，核对核心单词没有丢失。",
                "result_summary": "成功完成编码与解码往返，还原后的字符串同时包含 'hello' 和 'world'。",
                "explain": [
                    "先用 40 条样例短句快速训练出一个小型 BPE 分词器，让 'hello' 和 'world' 进入词表。",
                    "tok.encode('hello world').ids 把字符串切分成子词并查表转成整数列表，这是喂给神经网络的真实输入形态。",
                    "tok.decode(ids) 把整数列表查表拼回文本，并用断言确认原词均被正确还原；模型生成完新编号后正是靠这一步把结果呈现给用户。",
                ],
                "modify": [
                    "传入 tok.decode(ids, skip_special_tokens=False)，查看解码结果里是否包含 [CLS]、[SEP] 或 [PAD] 等特殊标记。",
                    "若使用 ByteLevel 或 WordPiece 分词模型，需同时配置对应的 decoder（如 decoders.ByteLevel()），否则还原出的文本会带有特殊前缀符号。",
                ],
                "limits": "因为预分词器和归一化规则会合并多余空格或改变大小写，decode(encode(text)) 并不保证与原始字符串逐字符完全相等，只能保证语义 token 一致。",
            },
            "batch-encode": {
                "title": "一次批量编码多条句子（encode_batch）",
                "goal": "将 3 条不同长度的句子打包传给 encode_batch，利用 Rust 底层多线程并行一次拿到 3 组编码结果。",
                "result_summary": "返回长度为 3 的编码结果列表，且每条句子的 ids 均非空。",
                "explain": [
                    "调用 tok.encode_batch(['one two', 'three', 'four one'])：相比用 Python for 循环逐句调用 encode，encode_batch 会在 Rust 底层自动并行处理，吞吐量高出一个数量级。",
                    "返回的是 3 个 Encoding 对象组成的列表，每个对象都带有 .ids、.tokens、.attention_mask 等属性。",
                    "断言确认返回数量为 3 且每条句子都产出了有效编号，验证批处理接口工作正常。",
                ],
                "modify": [
                    "传入句对列表 tok.encode_batch([('问题1', '文档1'), ('问题2', '文档2')])，批量编码问答或文本蕴含任务所需的双句输入。",
                    "在需要统一输出长度直接转张量前，先调用 tok.enable_padding() 再执行 encode_batch。",
                ],
                "limits": "默认未开启 enable_padding 时，encode_batch 返回的各条 Encoding 长度可能各不相同，不能直接拼成二维矩阵，需要按需显式开启填充。",
            },
            "truncate-and-pad": {
                "title": "同时开启截断与填充，把所有句子拉齐成固定长度",
                "goal": "给分词器配置最大长度 4，短句自动在右侧补 [PAD]、长句自动截断多余部分，让批量编码后的每条序列都严格等于 4。",
                "result_summary": "一短一长两条句子经批量编码后，输出编号长度均为 [4, 4]。",
                "explain": [
                    "先训练包含 '[PAD]' 的词表，再调用 tok.enable_padding(length=4, pad_token='[PAD]')：凡是不足 4 个词的短句，都会自动补上 [PAD] 对应的编号。",
                    "紧接着调用 tok.enable_truncation(max_length=4)：凡是超过 4 个词的长句，超出的尾部会被裁掉，避免超出模型最大上下文窗口。",
                    "批量编码 ['a', 'a b c d e'] 后检查两条结果的 len(x.ids)，结果正好都是 4，可直接拼成整齐的矩形批次送进模型。",
                ],
                "modify": [
                    "给生成式大模型（如 GPT/Llama）做批量推理时，把填充方向改为左侧：tok.enable_padding(direction='left', pad_token='[PAD]')，避免右侧占位符干扰续写。",
                    "省略 length=4 只保留 tok.enable_padding(pad_token='[PAD]')，即可按每个批次里最长的那句话动态补齐，减少多余计算。",
                ],
                "limits": "enable_padding 指定的 pad_token 必须事先存在于词表中（否则会报错或退化）；此外 enable_padding/enable_truncation 是持久生效的配置，后续不想生效时需调用 no_padding() / no_truncation() 关闭。",
            },
            "special-tokens-ids": {
                "title": "按名字查特殊符号编号，再从编号反查回符号文本",
                "goal": "查询训练时注册的特殊符号 '[PAD]' 在词表中的整数编号，并用该编号反向查回字符串，验证双向映射一致。",
                "result_summary": "成功查出 '[PAD]' 的非空编号并反向还原为 '[PAD]'，双向映射严格一致。",
                "explain": [
                    "训练时把 ['[UNK]', '[PAD]'] 写进 BpeTrainer 的 special_tokens 参数，确保它们被永久收录在词表开头，不会被拆分。",
                    "用 tok.token_to_id('[PAD]') 获取该符号对应的整数编号（如果词表里没有则返回 None，因此先断言 pid is not None）。",
                    "再用 tok.id_to_token(pid) 反查回字符串并确认等于 '[PAD]'：在给损失函数设置 ignore_index 或给模型传 pad_token_id 时经常需要这套双向核对。",
                ],
                "modify": [
                    "在已有分词器上通过 tok.add_special_tokens(['<|im_start|>', '<|im_end|>']) 追加对话模板专用标签，再查出它们的新编号。",
                    "遍历 tok.get_added_tokens_decoder() 一次性列出词表里所有已注册的特殊符号及其编号。",
                ],
                "limits": "如果在预训练模型基础上事后新增了特殊符号，光改分词器还不够，必须同步调用模型的 resize_token_embeddings(len(tokenizer)) 扩容词嵌入矩阵，否则前向计算会越界崩溃。",
            },
            "offset-mapping": {
                "title": "用 offsets 把每个切词精准对齐回原文字符位置",
                "goal": "编码句子后读取 Encoding.offsets 列表，核对每个 token 对应的 (起始字符下标, 结束字符下标) 都严密落在原文长度范围内。",
                "result_summary": "offsets 非空，且每个 token 的起止下标都满足 0 <= start <= end <= 原文长度。",
                "explain": [
                    "调用 enc = tok.encode(text) 后访问 enc.offsets：它返回一组 (start, end) 元组，精确记录每个切出来的子词在原始字符串 text 中的字符切片位置。",
                    "遍历每个 (start, end) 断言 0 <= start <= end <= len(text)：只要按 text[start:end] 切片，就能原样抓出原文对应的片段，这在命名实体识别（NER）和抽取式问答高亮答案时至关重要。",
                    "相比把 token 拼回字符串再去做模糊查找，offsets 不受大小写归一化或子词切分的影响，能 100% 准确定位原文。",
                ],
                "modify": [
                    "在循环里打印 (tok_str, text[s:e])，直观看到每个子词与原文切片的逐一对应关系。",
                    "把示例应用到抽取式问答后处理：拿到模型预测的起止 token 索引后，直接用 enc.offsets[start_tok][0] 和 enc.offsets[end_tok][1] 从原文截取答案。",
                ],
                "limits": "offsets 的对齐粒度取决于预分词器和归一化器（例如某些替换字符长度的归一化会改变映射细节）；特殊符号（如 [CLS]、[SEP]、[PAD]）对应的 offset 通常是 (0, 0)，切原文前需过滤掉。",
            },
            "vocab-size-get": {
                "title": "查看训练后分词器的实际词表大小（get_vocab_size）",
                "goal": "训练 BPE 分词器后查询当前词表总条目数，确认它大于保留符号数，为后续配置模型 vocab_size 提供准确数字。",
                "result_summary": "打印实际 vocab_size 并断言大于 1，验证词表已成功学习到语料中的子词。",
                "explain": [
                    "尽管训练器里把上限设为 vocab_size=70，但当训练语料很小、不重复子词不够多时，实际学出来的词表会小于上限。",
                    "调用 tok.get_vocab_size() 返回最终词表里的真实条目总数（默认包含通过 add_special_tokens 加入的特殊符号）。",
                    "初始化神经网络嵌入层（Embedding）时，词表维度必须不小于 get_vocab_size()，否则遇到高编号 token 时会发生下标越界。",
                ],
                "modify": [
                    "分别对比 tok.get_vocab_size(with_added_tokens=True) 和 False，看清基础词表与新增特殊符号各占多少位置。",
                    "打印 tok.get_vocab() 的前 20 项，检查词表里学到了哪些高频子词以及特殊符号排在什么编号。",
                ],
                "limits": "当把底层 tokenizers 包装进 Transformers 的 PreTrainedTokenizerFast 后，若在包装层额外添加了新 token，外层 len(hf_tok) 可能与底层词表数量存在差异，应以最终送入模型的分词器长度为准。",
            },
        },
    },
    "model-loading-training/safetensors": {
        "taxonomy": [
            {
                "id": "io",
                "name": "安全保存与加载张量权重",
                "description": "用 .safetensors 格式读写 NumPy 数组、PyTorch 张量以及包含多层权重的完整模型字典，彻底告别 pickle 反序列化安全风险。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["numpy", "读写 NumPy 数组"],
                    ["torch", "读写 PyTorch 张量"],
                    ["multi", "保存多层权重字典"],
                ],
            },
            {
                "id": "meta",
                "name": "免全量加载探测、切片与格式校验",
                "description": "读写自定义字符串元数据头、按需只取单个张量或局部切片、核对半精度/整型类型往返，并与传统 torch.save 对比验证。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["metadata", "自定义元数据头"],
                    ["open", "按需按键读取"],
                    ["slice", "只读张量局部切片"],
                    ["dtype", "多种数值类型往返"],
                    ["size", "与 torch.save 互验"],
                ],
            },
        ],
        "cases": {
            "save-load-numpy": {
                "title": "把 NumPy 数组存成 .safetensors 再无损读回",
                "goal": "将一个 2×3 的 float32 NumPy 数组写入 .safetensors 文件并重新读回，逐元素核对数值完全一致。",
                "result_summary": "打印 equal=True，读回的数组形状、数据类型和每个元素与原数组完全相等。",
                "explain": [
                    "从 safetensors.numpy 导入 save_file 和 load_file：safetensors 原生支持把命名张量字典直接落盘，且文件只存纯二进制数据和 JSON 头部，不会执行任意 Python 代码（比 pickle 安全得多）。",
                    "调用 save_file({'weight': arr}, path) 把数组按名字 'weight' 写入临时文件，再用 load_file(path)['weight'] 一次性读回。",
                    "用 np.array_equal(arr, loaded) 校验全部元素完全一致，证明序列化与反序列化过程零精度损失。",
                ],
                "modify": [
                    "把非连续切片（例如 arr[:, ::2]）保存前先调 np.ascontiguousarray(...) 转成连续内存，避免 safetensors 拒绝写入非连续数组。",
                    "在不需要安装 PyTorch 的纯推理或数据预处理环境里，用 safetensors.numpy 直接读取大模型权重文件做权重分析。",
                ],
                "limits": "依赖已安装 numpy；safetensors 只接受键值映射到连续多维数组的字典，不支持直接保存普通 Python 列表、标量字符串或任意自定义类对象。",
            },
            "save-load-torch": {
                "title": "把 PyTorch 张量存成 .safetensors 再原样读回",
                "goal": "将随机生成的 4×3 PyTorch 权重张量保存为 .safetensors 文件并加载恢复，验证每个浮点数比特位完全相同。",
                "result_summary": "打印 equal=True，加载回来的 PyTorch 张量与原权重逐位一致。",
                "explain": [
                    "使用 safetensors.torch 提供的 save_file / load_file，无需经过 NumPy 中转就能直接读写 torch.Tensor，支持零拷贝内存映射加载，启动大模型极快。",
                    "save_file({'weight': w}, path) 将权重字典落盘，load_file(path) 默认加载到 CPU 并返回一个键名相同的张量字典。",
                    "用 torch.equal(w, w2) 做逐位精确比对，确认读写往返没有发生数值漂移。",
                ],
                "modify": [
                    "加载时传入 load_file(path, device='cuda:0') 或 device='mps'，直接把权重读入目标 GPU 显存，跳过多余的 CPU 拷贝。",
                    "如果模型存在共享内存权重（tied weights，如输入输出词嵌入共享同一张表），改用 safetensors.torch.save_model(model, path) 和 load_model(model, path) 自动处理。",
                ],
                "limits": "需要环境已安装 PyTorch；如果字典里有两个不同的键指向同一块底层显存/内存（共享权重），直接调用 save_file 会报错提示数据别名冲突，需改用 save_model 或 clone 一份。",
            },
            "multi-tensor-dict": {
                "title": "一次保存并恢复包含多层参数的完整 state_dict",
                "goal": "构造模拟神经网络 state_dict 的多键张量字典（含层权重、偏置和分类头），整包保存为 .safetensors 再读回核对键名集合。",
                "result_summary": "成功写入并读回全部 3 个权重键（layer.weight、layer.bias、head.weight），键集合完全匹配。",
                "explain": [
                    "构造包含 'layer.weight'、'layer.bias'、'head.weight' 的字典，完整还原真实 PyTorch 模型 model.state_dict() 的层级命名风格。",
                    "单次 save_file(state, path) 会把所有张量的元信息（名称、形状、数据类型、字节偏移）写进文件开头的 JSON 头，再顺序拼接各张量的原始字节。",
                    "读回后断言 set(loaded) == set(state)，确保整套多层权重可以打包成单文件交付而不会丢键。",
                ],
                "modify": [
                    "直接传入真实模型的 state_dict：save_file(model.state_dict(), 'model.safetensors')，加载后再用 model.load_state_dict(load_file('model.safetensors')) 恢复。",
                    "加上形状与数值校验：all(torch.equal(loaded[k], v) for k, v in state.items())，确认每一层参数都毫发无损。",
                ],
                "limits": "单文件保存适合中小模型；对于几十 GB 的超大语言模型，把所有层塞进一个文件会导致下载和加载不便，通常需要按几 GB 一片切分成多个分片并配 model.safetensors.index.json 索引文件。",
            },
            "metadata-header": {
                "title": "在权重文件头里写入并读取自定义元数据（metadata）",
                "goal": "保存权重时一并写入 format='pt' 等字符串元数据，随后用 safe_open 只读文件头即可取出这些说明信息。",
                "result_summary": "成功从文件头读出 format='pt'，无需加载权重本体即可查看来源与版本备注。",
                "explain": [
                    "调用 save_file(..., metadata={'format': 'pt'})：safetensors 允许在文件头部 JSON 的 __metadata__ 区存放任意字符串键值对，常用于记录框架来源、训练步数、版本号或协议声明。",
                    "用 with safe_open(path, framework='np') as f: 打开文件并调用 f.metadata()：只解析开头几 KB 的头信息，哪怕权重文件有几十 GB 也能毫秒级读出元数据。",
                    "断言 meta['format'] == 'pt' 确认自定义备注已准确写入并可被下游工具识别（例如 Hugging Face Transformers 就靠这个字段识别 PyTorch 权重）。",
                ],
                "modify": [
                    "在 metadata 中记录模型版本、训练日期和评估指标，如 metadata={'format': 'pt', 'epoch': '3', 'val_loss': '0.42'}，让权重文件自带说明书。",
                    "写一个模型仓库巡检脚本，用 safe_open 批量扫目录里所有 .safetensors 文件的 metadata()，快速盘点每个权重对应的框架和训练配置。",
                ],
                "limits": "metadata 字典里的键和值都必须是纯字符串（str），不能直接放整数、列表或嵌套字典；如需存复杂结构，需先用 json.dumps 转成 JSON 字符串再写入。",
            },
            "safe-open-keys": {
                "title": "用 safe_open 列出所有键名并按需只读单个张量",
                "goal": "不一次性把整个文件读进内存，而是先用 safe_open 探测文件里有哪些权重键，再只取出需要的 'w' 张量进行计算。",
                "result_summary": "探测到键名列表 ['b', 'w']，且只加载 'w' 就准确算出元素之和为 3。",
                "explain": [
                    "用 with safe_open(path, framework='np') as f: 以懒加载（memory-mapped）方式打开文件：此时只读了文件头，几乎不占内存。",
                    "调用 sorted(f.keys()) 列出全部张量名称，再用 f.get_tensor('w') 按字节偏移直接定位并只读出 'w'，完全跳过不需要的 'b'。",
                    "在处理几十 GB 的大模型权重、只需要抽查某一层参数或按层流式转换格式时，这种按需读取能省下绝大部分内存。",
                ],
                "modify": [
                    "把 framework='np' 改成 framework='pt', device='cuda:0'，直接按需把指定层加载到指定显卡上，实现手工多卡切分加载。",
                    "在循环里按 f.keys() 逐个检查张量是否含 NaN/Inf，快速定位训练崩坏的异常层而不撑爆内存。",
                ],
                "limits": "safe_open 依赖内存映射，部分框架下取出的张量生命周期与 with 上下文绑定；如果需要在 with 块外面长期持有或修改数据，建议做一次拷贝，且退出 with 后不能再调用 f.get_tensor。",
            },
            "slice-tensor-load": {
                "title": "用 get_slice 只读大张量里的某一行切片",
                "goal": "面对一个 3×4 的二维权重矩阵，不把整张矩阵全读入内存，而是用 get_slice 只精准取出第 0 行并校验数值。",
                "result_summary": "成功只读出第 0 行 [0, 1, 2, 3]，与原始数组 arr[0] 完全一致。",
                "explain": [
                    "把 3×4 浮点矩阵存入 .safetensors 后，用 safe_open 打开并调用 f.get_slice('w')：它返回一个支持下标切片的懒加载句柄，此时尚未拷贝整张矩阵。",
                    "紧接着用 [0, :] 索引切片：safetensors 会自动换算出第 0 行在磁盘文件里的精确字节区间，只把这一行读进内存。",
                    "用 np.array_equal(row0, arr[0]) 验证结果无误；在多卡张量并行（Tensor Parallelism）加载超大词嵌入表或线性层时，每张卡正是靠 get_slice 只读自己负责的那一片。",
                ],
                "modify": [
                    "先打印 s = f.get_slice('w'); print(s.get_shape(), s.get_dtype())，在不读任何实际权重数据的前提下先查看张量形状和精度。",
                    "改为切片多行或局部列（如 s[1:3, :2]），验证任意连续或跨步子块提取。",
                ],
                "limits": "返回对象的类型受 safe_open 的 framework 参数控制（'np' 返回 NumPy 数组，'pt' 返回 PyTorch Tensor）；此外过于零碎的高维跨步切片仍可能需要读取较多磁盘页，尽量沿最外维切片效率最高。",
            },
            "dtype-roundtrip": {
                "title": "验证 float16、int64 等不同数值精度原样往返",
                "goal": "在同一个 .safetensors 文件里混合保存半精度浮点（float16）和 64 位整数（int64），读回后确认各自的数据类型分毫不差。",
                "result_summary": "读回后 f16 保持 float16、i64 保持 int64，没有发生隐式类型提升或截断。",
                "explain": [
                    "构造包含 np.float16（常用于大模型半精度推理省显存）和 np.int64（常用于词编号或索引表）的混合字典。",
                    "safetensors 会在 JSON 头部为每个张量单独记录精确的数据类型标签（如 F16、I64）并按统一小端序存原始字节，因此同一个文件里可以自由混存多种精度。",
                    "读回后分别断言 loaded['f16'].dtype == np.float16 和 loaded['i64'].dtype == np.int64，确保量化/半精度权重不会在保存读取时被误转成 float32。",
                ],
                "modify": [
                    "换用 safetensors.torch 额外测试 torch.bfloat16（大脑浮点，现代大模型训练主力精度）和 torch.uint8 量化权重的往返。",
                    "同时用 np.array_equal 核对数值内容，确保特殊浮点值（如极小值）在半精度下也没有变化。",
                ],
                "limits": "字节端序由格式规范统一按小端序处理；注意 NumPy 原生不包含 bfloat16 类型，若权重含 bfloat16 需通过 safetensors.torch 或 ml_dtypes 等支持库加载。",
            },
            "file-size-vs-pickle": {
                "title": "同一份权重分别用 safetensors 与 torch.save 互验",
                "goal": "把同一张 32×32 随机权重分别保存为 .safetensors 和传统 .pt（pickle）文件，再分别读回比对，确认两种格式恢复出的数值完全一致。",
                "result_summary": "打印 both ok，safetensors 与 torch.load(weights_only=True) 恢复出的张量与原权重逐位相等。",
                "explain": [
                    "分别用 safetensors.torch.save_file 写出 a.safetensors，用 torch.save 写出传统 PyTorch 文件 a.pt，模拟从旧格式向安全格式迁移的场景。",
                    "读回传统 .pt 文件时显式传了 map_location='cpu', weights_only=True：这是 PyTorch 官方推荐的安全加载参数，用于尽量降低 pickle 执行恶意代码的风险。",
                    "断言 torch.equal(w, w1) and torch.equal(w, w2)：证明把旧项目里的 .pt 权重迁移成 .safetensors 不会改变任何参数数值，且还能获得免代码执行的安全保障与更快加载速度。",
                ],
                "modify": [
                    "打印 st.stat().st_size 和 pt.stat().st_size 对比两种格式在当前张量规模下的文件字节数差异（小张量下主要体现文件头开销）。",
                    "把这段逻辑封装成一个小转换脚本，批量把旧项目的 .bin / .pt 权重转存为更安全的 .safetensors。",
                ],
                "limits": "两种格式的文件体积会随头部元数据、ZIP 压缩选项和字节对齐而略有差异，本例仅验证数值等价性，不作为体积或加载速度的基准测试。",
            },
        },
    },
    "model-loading-training/accelerate": {
        "taxonomy": [
            {
                "id": "core",
                "name": "一套代码跑通单机/多卡的核心接口",
                "description": "用 Accelerator 统一接管模型与优化器包装（prepare）、反向传播（backward）、主进程日志打印以及拆包取回原模型（unwrap）。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["prepare", "统一包装模型与优化器"],
                    ["backward", "统一反向传播入口"],
                    ["print", "只在主进程打印日志"],
                    ["unwrap", "拆包取回原始模型"],
                ],
            },
            {
                "id": "train",
                "name": "训练工程辅助：累积、汇总、存档与设备",
                "description": "涵盖梯度累积（小显存模拟大批量）、跨卡汇总评估张量（gather）、完整训练状态断点续训（save_state）和自动设备识别。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["accum", "梯度累积上下文"],
                    ["gather", "跨进程汇总张量"],
                    ["state", "保存与恢复训练状态"],
                    ["device", "查看当前计算设备"],
                ],
            },
        ],
        "cases": {
            "accelerator-prepare": {
                "title": "用 Accelerator.prepare 统一包装模型与优化器",
                "goal": "初始化 Accelerator，将普通的 PyTorch Linear 模型和 Adam 优化器交给 acc.prepare 统一托管，再在自动识别的设备上跑通一次前向计算。",
                "result_summary": "成功在当前设备跑通前向推理，输出形状为 [4, 2]，代码无需手写 .to(device) 或 DDP 包装。",
                "explain": [
                    "创建 acc = Accelerator() 后调用 model, opt = acc.prepare(model, opt)：Accelerate 会根据当前硬件环境自动把模型搬到 CPU/GPU/MPS，并在多卡启动时自动套上分布式（DDP/FSDP）包装。",
                    "构造测试输入时使用 device=acc.device：不用在代码里硬编码 'cuda' 或 'cpu'，同一份脚本从笔记本 CPU 搬到八卡 GPU 集群一行代码都不用改。",
                    "验证输出形状 torch.Size([4, 2]) 正常，说明被包装后的模型对外调用方式与原 PyTorch 模型完全一致。",
                ],
                "modify": [
                    "把 DataLoader 和学习率调度器（lr_scheduler）也一并传进 acc.prepare(model, opt, train_loader, scheduler)，多卡时数据会自动按卡切分不重复。",
                    "在命令行用 accelerate launch train.py 启动同一份脚本，即可无缝切换到多卡并行或混合精度模式。",
                ],
                "limits": "当前演示环境为单进程 CPU，不会触发真正的多卡分布式通信；多卡运行时请确保所有需要同步的组件（模型、优化器、数据加载器）都经过同一次 prepare。",
            },
            "accelerator-backward": {
                "title": "用 accelerator.backward 替代原生 loss.backward()",
                "goal": "用 MSE 均方误差算完损失后，调用 acc.backward(loss) 完成反向传播并执行一步 SGD 更新，验证模型权重确实发生了变化。",
                "result_summary": "打印 changed=True，证明经 acc.backward 后梯度正常回传并驱动参数更新。",
                "explain": [
                    "先用 before = model.weight.detach().clone() 拍下更新前的权重快照，方便训练一步后做对照。",
                    "核心变化在于用 acc.backward(loss) 替代传统的 loss.backward()：当你开启 fp16 混合精度或使用 DeepSpeed/FSDP 时，Accelerate 会在这里自动完成梯度缩放（GradScaler）和跨卡梯度同步。",
                    "执行 opt.step() 后用 not torch.allclose(before, model.weight) 确认权重确实更新了，说明整条前向→反向→更新链路畅通。",
                ],
                "modify": [
                    "初始化时传入 Accelerator(mixed_precision='bf16') 或 'fp16'（在支持的 GPU 上），不用改任何反向传播代码即可开启混合精度加速。",
                    "在 acc.backward(loss) 和 opt.step() 之间加上 acc.clip_grad_norm_(model.parameters(), 1.0)，防止大梯度引发训练发散。",
                ],
                "limits": "在纯 CPU 环境下原生 fp16 混合精度支持有限（容易报错或变慢）；混合精度收益主要体现在支持 Tensor Core 的现代 GPU 上。",
            },
            "accelerator-print": {
                "title": "用 accelerator.print 只在主进程打印干净日志",
                "goal": "调用 acc.print 输出训练提示并检查 acc.is_main_process，避免多卡并行时每张卡各打一遍导致终端刷屏。",
                "result_summary": "正常输出日志且 acc.is_main_process 为 True（单进程本身即为主进程）。",
                "explain": [
                    "如果直接用 Python 原生 print(...)，在 8 卡分布式训练时同一句日志会瞬间重复刷出 8 遍，日志极难阅读。",
                    "acc.print('hello from accelerator') 内部自动判断当前进程是不是主进程（rank 0），只在主进程打印一次，其余工作进程静默跳过。",
                    "同时可通过 acc.is_main_process 布尔属性来守护其他只需做一次的副作用操作，比如写本地评估报告或上报实验监控。",
                ],
                "modify": [
                    "把 tqdm 进度条包装成 tqdm(loader, disable=not acc.is_local_main_process)，保证每台机器只显示一条清爽的进度条。",
                    "在保存文件或初始化 Weights & Biases/MLflow 实验记录前，加上 if acc.is_main_process: 避免多进程同时写同一个文件互相覆盖。",
                ],
                "limits": "本例在单进程下运行，只能看到主进程打印的效果；真正体现去重价值是在 accelerate launch 启动多进程多卡训练时。",
            },
            "unwrap-model": {
                "title": "用 unwrap_model 拆掉分布式外壳取回原始模型",
                "goal": "把经过 acc.prepare 包装的模型通过 acc.unwrap_model 还原，核对取回对象的类型依然是原始的 nn.Linear。",
                "result_summary": "打印 Linear 且 isinstance(raw, nn.Linear) 断言通过，安全拿到无外壳的原模型。",
                "explain": [
                    "在多卡分布式训练时，acc.prepare(model) 会把原始模型套进 DistributedDataParallel 等外壳里，导致直接调用 model.save_pretrained(...) 或访问自定义属性时找不到方法，且权重键名会多出 'module.' 前缀。",
                    "调用 raw = acc.unwrap_model(model) 会自动剥掉所有分布式和编译包装层，交回干净的原始 nn.Module。",
                    "在训练结束导出最终权重给推理服务使用时，先 unwrap 再保存是避免权重键名不匹配的标准做法。",
                ],
                "modify": [
                    "保存 Hugging Face 模型时先写 acc.wait_for_everyone()，再在主进程里执行 acc.unwrap_model(model).save_pretrained(save_dir, save_function=acc.save)。",
                    "如果想在训练中途调用原模型自带的 generate() 方法做抽样预览，也应先用 acc.unwrap_model(model) 取回原对象再调用。",
                ],
                "limits": "在单进程 CPU 环境下 prepare 不会套 DDP 外壳，因此本例中 unwrap 近似恒等操作；若启用了 FSDP 分片权重，导出完整参数还需配合 acc.get_state_dict(model) 汇总分片。",
            },
            "grad-accumulation": {
                "title": "用 acc.accumulate 实现梯度累积（小显存模拟大批量）",
                "goal": "配置每 2 个微批次累积一次梯度，在 with acc.accumulate(model): 上下文里循环跑 2 步，演示无需手写取模判断的自动梯度累积写法。",
                "result_summary": "顺利跑完 2 个微批次累积周期（steps=2），自动完成梯度延迟同步与参数更新。",
                "explain": [
                    "初始化 Accelerator(gradient_accumulation_steps=2)：当显存塞不下大 batch 时，把大 batch 拆成 2 个小批次连续算梯度再合起来更新一次，等效于把批量翻倍。",
                    "用 with acc.accumulate(model): 包住前向、acc.backward(loss)、opt.step() 和 opt.zero_grad()：Accelerate 会自动帮你把 loss 按步数缩放，并在前几步暂缓跨卡同步与参数更新，直到凑满第 2 步才真正更新并清零梯度。",
                    "相比手写 if (step + 1) % accum == 0 的易错模板，accumulate 上下文把多卡 no_sync 优化和边界条件都封装好了。",
                ],
                "modify": [
                    "在循环里打印 acc.sync_gradients，观察第 1 步为 False（只累积不更新）、第 2 步为 True（真正更新参数）的切换节奏。",
                    "调整 gradient_accumulation_steps=4 或 8，在不增加单步显存占用的情况下平滑放大有效训练批量。",
                ],
                "limits": "本例在单进程 CPU 上只演示了接口用法；多卡环境下 accumulate 还会自动跳过非同步步的跨卡通信以提速，但注意最后一个不完整 epoch 末尾剩余步数也要正确处理。",
            },
            "gather-for-metrics": {
                "title": "用 acc.gather 汇总各进程预测张量用于统一算指标",
                "goal": "调用 acc.gather 收集本地张量，演示在评估阶段如何把分散在不同显卡上的预测结果拼成完整张量再算准确率。",
                "result_summary": "在单进程下成功返回形状保持为 [4] 的张量；多卡环境下则自动拼接所有卡的批次结果。",
                "explain": [
                    "在多卡评估时，验证集会被拆到每张卡上各算一部分，如果只在本地算准确率，每张卡看到的都不是完整验证集。",
                    "调用 g = acc.gather(t) 会把所有进程上的张量 t 收集并沿第 0 维拼成一份全局完整张量，方便统一计算精准的评估指标。",
                    "单进程运行时 gather 会原样返回，因此同一套评估代码无需为单机和集群写两套分支。",
                ],
                "modify": [
                    "评估验证集样本数不能被卡数整除时，改用 acc.gather_for_metrics((preds, labels))：它会自动剔除分布式采样器为凑齐整除而重复补出来的尾部样本，防止评估指标虚高或偏移。",
                    "在 gather 之前如果各张卡上的序列长度不同，先用 acc.pad_across_processes(t, dim=1, pad_index=pad_id) 拉齐维度再汇总。",
                ],
                "limits": "单进程运行时输出形状与输入完全相同，只有在多进程/多卡环境下才会看到第 0 维按进程数成倍拼接；另外传入 gather 的张量在各卡上除第 0 维外其余维度必须一致。",
            },
            "save-state-checkpoint": {
                "title": "用 save_state / load_state 保存并恢复完整训练检查点",
                "goal": "将 prepare 后的模型权重、优化器状态和随机数状态整包存入临时检查点目录，再完整加载恢复，验证断点续训往返流程。",
                "result_summary": "打印 loaded，成功把完整训练状态落盘并无异常恢复。",
                "explain": [
                    "初始化 Accelerator(project_dir=td) 并 prepare 模型与优化器后，调用 acc.save_state(str(ckpt))：与只存模型权重的 save_pretrained 不同，save_state 会把模型参数、Adam 优化器动量、学习率进度以及各设备随机数种子一并保存。",
                    "随后调用 acc.load_state(str(ckpt)) 即可把所有状态原样拉回，哪怕训练中途机器重启或抢占式 GPU 被回收，也能无缝接着刚才的步数继续练。",
                    "整个目录由 Accelerate 自动按标准结构组织，单卡和多卡都能用同一行代码存读。",
                ],
                "modify": [
                    "初始化时配合 ProjectConfiguration(project_dir=..., automatic_checkpoint_naming=True, total_limit=3)，让框架自动按步数编号存档并只保留最近 3 份，防止硬盘被检查点撑爆。",
                    "若还有自定义计数器（如当前 epoch 或 best_score），可调用 acc.register_for_checkpointing(obj) 把它一并纳入 save_state 自动保存。",
                ],
                "limits": "检查点目录结构由 Accelerate 内部约定管理，不要手动删改里面的文件；恢复状态时必须先构造并 prepare 结构一致的模型和优化器，再调用 load_state。",
            },
            "accelerator-device": {
                "title": "用 accelerator.device 自动识别当前可用的计算设备",
                "goal": "初始化 Accelerator 后直接读取 acc.device，自动拿到当前环境对应的计算设备标识（CPU、CUDA 显卡或 Apple MPS）。",
                "result_summary": "成功打印当前设备名并确认属于合法设备集合（cpu/cuda/cuda:0/mps）。",
                "explain": [
                    "创建 acc = Accelerator() 时，框架会自动探测当前机器是否装有可用的 NVIDIA CUDA、Apple Silicon MPS 或其他加速器，没有时平滑回退到 CPU。",
                    "读取 acc.device 即可拿到一个标准的 torch.device 对象，用来把新创建的临时张量放到与模型一致的设备上。",
                    "通过断言验证返回值属于常见设备集合，省去了到处手写 torch.cuda.is_available() 的繁琐判断。",
                ],
                "modify": [
                    "调试阶段想强制在 CPU 上跑而不动用显卡时，只需改成 Accelerator(cpu=True) 即可一键切换。",
                    "打印 acc.num_processes、acc.process_index 和 acc.mixed_precision，在训练脚本开头输出一份清晰的环境自检摘要。",
                ],
                "limits": "本机演示环境没有独立 CUDA 显卡，因此默认探测到的是 CPU 或本机可用设备；在多卡环境下，每个进程拿到的 acc.device 会自动对应各自专属的那张卡（如 cuda:0、cuda:1）。",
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

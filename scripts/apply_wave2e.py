#!/usr/bin/env python3
"""Wave 2E upgrade: rag-vector (python-docx, unstructured) + data-validation (instructor, tiktoken, tenacity)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES: dict[str, dict] = {
    "rag-vector/python-docx": {
        "taxonomy": [
            {
                "id": "create-read",
                "name": "新建与读取 Word 文档",
                "description": "不打开 Word 软件，直接用 Python 从零生成 `.docx` 文件，或把已有文档里的正文段落全部提取出来。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["create", "从零生成文档"],
                    ["read", "提取正文段落"],
                ],
            },
            {
                "id": "styles-runs",
                "name": "多级标题与局部文字格式",
                "description": "给文档加上可生成目录的多级标题（Heading 1/2/3），以及在同一句话里给个别词单独加粗、斜体或改字号。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["heading", "多级标题样式"],
                    ["runs", "句内加粗/斜体/字号"],
                ],
            },
            {
                "id": "tables",
                "name": "Word 表格写入与提取",
                "description": "用代码创建带边框的网格表格并填数据，或把 Word 里的表格批量读成 Python 二维列表，方便入库或做知识库切分。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["write-table", "新建并填充表格"],
                    ["read-table", "读取表格数据"],
                ],
            },
            {
                "id": "structure-meta",
                "name": "分页控制与文档属性",
                "description": "在指定段落间强制换页，以及读写 Word 文件的隐藏属性信息（标题、作者、主题）。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["pagebreak", "插入分页符"],
                    ["props", "读写文件属性"],
                ],
            },
        ],
        "cases": {
            "create-simple-docx": {
                "title": "从零新建一份带标题和正文的 Word 文档并保存",
                "goal": "想用脚本批量生成合同、周报或说明文档，但不想手动打开 Word 敲字？用 `Document()` 建一个空白文档对象，调 `add_heading` 和 `add_paragraph` 往里塞内容再 `save()`，几行代码就能生成标准 `.docx` 文件。",
                "result_summary": "成功生成 `fixtures/created_simple.docx`（大于 1 KB），重新打开校验首段为标题且至少包含 3 段非空文本。",
                "explain": [
                    {
                        "target": "doc = Document() 新建内存文档对象",
                        "text": "不传路径调用 `Document()` 时，库会自动加载内置的空白 Word 模板，后续所有标题、段落、表格都先加到内存里，直到调用 `save()` 才真正落盘。",
                    },
                    {
                        "target": "add_heading(..., level=1) 与 add_paragraph(...)",
                        "text": "`add_heading` 会添加带层级样式的标题段落（level=1 是一级大标题），`add_paragraph` 则追加普通正文段落，每次调用都会自动换行起新段。",
                    },
                    {
                        "target": "重新打开校验（Round-trip 验证）",
                        "text": "保存后用 `Document(str(OUT))` 再读一遍并过滤空段，既确认文件没损坏，也确认写进去的中文内容能原样读回。",
                    },
                ],
                "modify": [
                    {
                        "change": "基于公司现有 Word 模板（带页眉 Logo 和固定字体）生成新文档",
                        "how": "把 `Document()` 改成 `Document('company_template.docx')`，追加内容后另存为新文件名，就能直接沿用模板的样式和版式。",
                    },
                    {
                        "change": "往文档里插入一张本地图片",
                        "how": "引入 `from docx.shared import Inches`，调用 `doc.add_picture('chart.png', width=Inches(5.5))` 即可把图表按指定宽度插进正文。",
                    },
                ],
                "limits": "本案例只演示最基础的正文与标题写入，未涉及页眉页脚、分栏或复杂页面边距设置；且 `python-docx` 只支持 `.docx` 格式，无法直接读写老式的 `.doc` 二进制文件。",
            },
            "read-paragraphs": {
                "title": "打开已有 Word 文档，把所有非空正文段落按顺序提取出来",
                "goal": "做知识库（RAG）导入或批量文档审核时，第一步就是把 `.docx` 里的文字全部抽成纯文本列表。用 `Document(path)` 打开文件后遍历 `doc.paragraphs`，过滤掉用来占位的空白回车行，就能拿到干干净净的段落序列。",
                "result_summary": "打开 `fixtures/sample_read.docx` 并按序号打印全部非空段落，断言包含「读取样例」和「Alpha 段落」。",
                "explain": [
                    {
                        "target": "doc.paragraphs 列表",
                        "text": "Word 文档里的每一段（包括标题和普通正文）都是 `doc.paragraphs` 里的一个 `Paragraph` 对象，取 `.text` 就能拿到这一段的完整文字。",
                    },
                    {
                        "target": "if p.text.strip() 过滤空段落",
                        "text": "人工排版 Word 时经常多敲几个回车留白，这些空行在 `doc.paragraphs` 里会表现为 `''` 或纯空格，用 `.strip()` 过滤后能避免给下游切块制造一堆垃圾空块。",
                    },
                    {
                        "target": "ensure_fixture() 自动准备样例文件",
                        "text": "如果样例文件还不存在就先自动生成一份，保证脚本在任何干净环境都能一键独立跑通。",
                    },
                ],
                "modify": [
                    {
                        "change": "同时记录每段是不是标题，方便按章节切分知识库",
                        "how": "遍历时把 `(p.style.name, p.text)` 一起存下来，遇到 `Heading 1`/`Heading 2` 就作为新章节的开头。",
                    },
                    {
                        "change": "把正文和表格里的文字一次性全提取出来",
                        "how": "除了遍历 `doc.paragraphs`，再额外遍历 `doc.tables` 里的每一行每一格，或用底层 `doc.element.body` 按真实出现顺序混排读取。",
                    },
                ],
                "limits": "`doc.paragraphs` 只包含文档顶层正文里的段落，不包含表格单元格、文本框、页眉页脚或批注里的文字；读取表格内容需要单独遍历 `doc.tables`。",
            },
            "heading-styles-basic": {
                "title": "用 Heading 1/2/3 写多级标题，让 Word 自动识别大纲目录",
                "goal": "很多人用代码生成 Word 时只调大字号加粗来“假装标题”，结果打开 Word 导航窗格空空如也、也生成不了自动目录。用 `add_heading(text, level=1/2/3)` 写入真正的内置标题样式，既美观又能被 Word 和文档解析器准确识别层级。",
                "result_summary": "写入一、二、三级标题与正文并保存，重开后确认段落样式列表包含 `Heading 1`、`Heading 2`、`Heading 3`。",
                "explain": [
                    {
                        "target": "add_heading('一级标题', level=1)",
                        "text": "`level` 参数支持 0～9：`level=0` 是文档总标题（Title 样式），`level=1` 到 `9` 对应 `Heading 1` 到 `Heading 9`，写入后 Word 左侧导航栏会自动出现折叠大纲。",
                    },
                    {
                        "target": "p.style.name 读取段落样式名",
                        "text": "重新打开文档后检查 `p.style.name`，标题段落会显示 `'Heading 1'` 等，普通正文则是 `'Normal'`，这也是后续做按标题切分的判断依据。",
                    },
                    {
                        "target": "doc.styles 与 WD_STYLE_TYPE.PARAGRAPH",
                        "text": "文档里所有可用样式都注册在 `doc.styles` 中，按 `WD_STYLE_TYPE.PARAGRAPH` 过滤就能确认当前模板里有哪些段落样式可用。",
                    },
                ],
                "modify": [
                    {
                        "change": "给中文标题统一指定中文字体（避免在部分电脑上回退成宋体或乱码）",
                        "how": "修改 `doc.styles['Heading 1'].font.name = '微软雅黑'`，并在底层 XML 的 `rFonts` 中同步设置 `w:eastAsia` 字体属性。",
                    },
                    {
                        "change": "在文档开头加一个居中总标题（Title 样式）",
                        "how": "调用 `doc.add_heading('年度技术报告', level=0)`，它会应用内置的 `Title` 样式而不是 `Heading 1`。",
                    },
                ],
                "limits": "`add_heading` 依赖文档模板中已经定义了对应的 `Heading N` 样式；内置空白模板自带这些样式，但如果加载了被深度删改过的第三方模板，可能会因缺少样式名而报错。",
            },
            "run-formatting": {
                "title": "在同一段落里给不同词语单独加粗、斜体或改字号（Run 局部样式）",
                "goal": "想在一句话里只把**关键词加粗**、把*英文斜体*、把重点数字放大到 14 号字，而不是整段一起变？在 Word 的底层结构里，一个段落（Paragraph）是由多个“文字片段（Run）”拼起来的，给每个片段单独调样式就能精确控制局部排版。",
                "result_summary": "在同一段落内依次添加 3 个 Run（加粗、斜体、14pt），保存重开后断言 3 个片段的属性与拼接文本全部正确。",
                "explain": [
                    {
                        "target": "什么是 Run（文字片段）？",
                        "text": "段落决定对齐和行距，而“同一段内样式相同的一小串连续字符”叫一个 Run。调用 `p.add_run('加粗')` 会在段落末尾接上一小段独立可控的文字。",
                    },
                    {
                        "target": "r1.bold = True / r2.italic = True / r3.font.size = Pt(14)",
                        "text": "`bold` 和 `italic` 直接设布尔值即可；字号必须用 `docx.shared.Pt(14)` 包装成磅值单位（Word 里的 14pt 约等于小四到四号字）。",
                    },
                    {
                        "target": "doc2.paragraphs[0].runs 读回片段列表",
                        "text": "重开文档后，`p.text` 会把所有 Run 拼成整句，而 `p.runs` 会保留原本的分段样式，方便程序做格式校验或高亮提取。",
                    },
                ],
                "modify": [
                    {
                        "change": "给重点词汇加上红色字体或下划线",
                        "how": "引入 `from docx.shared import RGBColor`，设置 `r1.font.color.rgb = RGBColor(0xD9, 0x30, 0x25)` 和 `r1.underline = True`。",
                    },
                    {
                        "change": "做“关键词高亮器”：把一段话里命中的词自动加粗",
                        "how": "先用 `re.split(f'({keyword})', text)` 把句子拆成普通片段和关键词片段，循环 `p.add_run(part)` 并只对匹配项设 `bold = True`。",
                    },
                ],
                "limits": "如果在 Word 软件里手动改过某几个字，Word 有时会把肉眼看起来连续的一句话拆成好几个碎 Run，因此做文本替换时若直接按 Run 匹配可能会漏掉跨 Run 的关键词；且部分主题字体可能被客户端 Word 主题覆盖。",
            },
            "create-table": {
                "title": "在 Word 里创建带网格边框的 2×3 表格并填入表头与数据",
                "goal": "自动生成报价单、评分表或实验结果汇总时，手动对齐空格极易跑偏。用 `doc.add_table(rows, cols)` 直接画出一个带网格线的真表格，再按行列坐标把数据填进单元格，导出后在 Word 里随时可以继续编辑。",
                "result_summary": "成功写出含 2 行 3 列网格表格的 `fixtures/table_write.docx`，重开校验表头「姓名」与数据「95」完整可读回。",
                "explain": [
                    {
                        "target": "table = doc.add_table(rows=2, cols=3)",
                        "text": "按指定行数和列数创建表格对象；如果数据行数动态变化，也可以先建 1 行表头，后续用 `table.add_row()` 逐行追加。",
                    },
                    {
                        "target": "table.style = 'Table Grid'",
                        "text": "`python-docx` 默认创建的表格是“无边框透明网格”，加上 `'Table Grid'` 样式才会显示清晰的黑色实线边框。",
                    },
                    {
                        "target": "table.cell(r, c).text = val",
                        "text": "用从 0 开始的行号 `r` 和列号 `c` 定位单元格并写入文字，双层循环即可把 Python 二维列表直接灌进表格。",
                    },
                ],
                "modify": [
                    {
                        "change": "让第一行表头文字自动加粗，区分表头与数据行",
                        "how": "写完单元格后遍历 `for cell in table.rows[0].cells: cell.paragraphs[0].runs[0].bold = True`。",
                    },
                    {
                        "change": "从 Pandas DataFrame 或 CSV 直接生成 Word 表格",
                        "how": "先用 `df.columns` 填第 0 行，再遍历 `df.itertuples(index=False)` 调用 `row_cells = table.add_row().cells` 逐列赋值 `str(val)`。",
                    },
                ],
                "limits": "本案例未覆盖单元格合并（`cell.merge()`）、嵌套表格或自定义单元格底色填充；如需精细列宽，记得同时关闭 `table.autofit = False` 再逐格设置宽度。",
            },
            "read-table-cells": {
                "title": "把 Word 里的表格批量读取成二维字符串列表，方便后续分析或入库",
                "goal": "很多业务数据（如参数表、合同清单、排期表）都藏在 Word 表格里，直接读 `doc.paragraphs` 会把它们漏掉。遍历 `doc.tables` 的每一行和每个单元格，就能把 Word 表格还原成标准的二维列表，直接转成 CSV、JSON 或喂给大模型。",
                "result_summary": "读取 `fixtures/table_read.docx` 中的首张表格，提取并断言二维列表 `[['A1', 'B1'], ['A2', 'B2']]`。",
                "explain": [
                    {
                        "target": "doc.tables[0].rows 与 row.cells",
                        "text": "文档里所有顶层表格按顺序存放在 `doc.tables` 列表中；每个表格按行（`rows`）和每行的单元格（`cells`）两层结构组织。",
                    },
                    {
                        "target": "cell.text.strip() 清理首尾换行与空格",
                        "text": "Word 单元格里的文本经常附带多余的换行或前后空白，用 `.strip()` 清洗后数据更规整，可直接用于断言或转存表格。",
                    },
                    {
                        "target": "列表推导式一步打平为二维数组",
                        "text": "`[[cell.text.strip() for cell in row.cells] for row in doc.tables[0].rows]` 一行就能得到类似表格矩阵的嵌套列表。",
                    },
                ],
                "modify": [
                    {
                        "change": "把文档里的每一张表格都转成 Markdown 表格喂给大模型",
                        "how": "用 `'| ' + ' | '.join(row) + ' |'` 拼出表头行、分隔线 `| --- |` 和数据行，RAG 检索时表格语义保留度远高于纯文本拼接。",
                    },
                    {
                        "change": "一次性遍历整篇文档里的全部表格而不只读第一张",
                        "how": "把 `doc.tables[0]` 改成外层循环 `for idx, tbl in enumerate(doc.tables):`，按编号分别导出。",
                    },
                ],
                "limits": "如果 Word 表格存在纵向或横向“合并单元格”，`row.cells` 会在被合并的每个位置重复返回同一个单元格对象，导致读取结果出现重复文本，需要通过比对底层 `_tc` 对象去重。",
            },
            "page-break-section": {
                "title": "在两段正文之间插入硬分页符，让下一章稳稳从新的一页开始",
                "goal": "用一连串空回车把文字“顶到下一页”是最容易翻车的排版方式——前面多写两行，后面整份文档的页码全乱了。用 `run.add_break(WD_BREAK.PAGE)` 插入真正的 Word 分页符，无论前面怎么增删文字，下一段永远稳居新页顶部。",
                "result_summary": "生成包含两页内容的 `fixtures/pagebreak.docx`，既验证两段文字完整保留，也解包底层 XML 确认写入了 `w:type=\"page\"` 分页标记。",
                "explain": [
                    {
                        "target": "run.add_break(WD_BREAK.PAGE) 插入硬分页符",
                        "text": "分页符属于 Run 级元素，挂在段落里的 `Run` 上即可强制换页（也可用快捷方法 `doc.add_page_break()`，底层效果等价）。",
                    },
                    {
                        "target": "用 zipfile 检查 word/document.xml",
                        "text": "`.docx` 本质上是一个 ZIP 压缩包，正文内容存在 `word/document.xml` 里；脚本直接解包检查 `w:type=\"page\"`，确凿验证分页符确实写入了文档。",
                    },
                    {
                        "target": "分页不影响 paragraphs 文本提取",
                        "text": "重新打开文档遍历 `paragraphs` 时，前后两页的正文文本依然按顺序完整读出，分页符不会破坏文字内容。",
                    },
                ],
                "modify": [
                    {
                        "change": "更简洁地直接插入分页符",
                        "how": "如果不需要把分页符嵌在已有段落中间，直接调用 `doc.add_page_break()` 一行即可搞定。",
                    },
                    {
                        "change": "想让下一页改成横向页面（例如放宽表格）",
                        "how": "单纯分页符改不了纸张方向，需改用 `sec = doc.add_section()` 新建分节，再把新节的 `sec.orientation` 设为横向并互换宽高。",
                    },
                ],
                "limits": "本案例只做“分页”而不“分节”，因此前后两页共用同一套页眉、页脚和纸张方向；如需独立页眉或横竖混排，必须使用分节符（`add_section`）。",
            },
            "core-properties-meta": {
                "title": "给 Word 文档写入并读取内置文件属性（标题、作者、主题）",
                "goal": "企业批量归档合同或知识库入库时，除了正文，往往还需要记录“这份文件是谁生成的、属于什么主题”。用 `doc.core_properties` 可以直接读写 Word 文件自带的隐藏元数据卡片（右键属性里能看到），无需把这些信息硬塞进正文。",
                "result_summary": "写入 `title='Gallery Demo'`、`author='gallery-bot'`、`subject='python-docx'` 并保存，重开后断言三项属性完全一致。",
                "explain": [
                    {
                        "target": "doc.core_properties 属性对象",
                        "text": "对应 Word 菜单「文件 → 信息/属性」里的标准元数据，支持 `title`（标题）、`author`（作者）、`subject`（主题）、`keywords`（关键词）、`comments`（备注）等常用字段。",
                    },
                    {
                        "target": "保存后重开校验元数据持久化",
                        "text": "修改属性后必须调用 `doc.save()` 才会写入压缩包内的 `docProps/core.xml`；重开后直接读取 `doc2.core_properties` 即可验证。",
                    },
                    {
                        "target": "做文档索引与审计追踪很省事",
                        "text": "在知识库抓取流程中，可以顺手把 `author`、`created`、`modified` 抽出来写进向量库的 metadata，方便按作者或更新时间筛选文档。",
                    },
                ],
                "modify": [
                    {
                        "change": "同时写入关键词、分类和备注信息",
                        "how": "继续赋值 `cp.keywords = 'RAG, 合同'`、`cp.category = '法务归档'`、`cp.comments = '由自动化流水线生成'`。",
                    },
                    {
                        "change": "批量扫描整个文件夹下所有 Word 的作者和最后修改时间",
                        "how": "用 `Path('docs').glob('*.docx')` 遍历文件，读 `doc.core_properties.author` 和 `doc.core_properties.modified` 汇总成清单。",
                    },
                ],
                "limits": "`core_properties` 只涵盖 Office 标准内置属性；如果你需要在 Word 里添加公司专属的“自定义属性”（Custom Properties，如合同编号、审批状态），需要通过其它 XML 扩展或专用 API 实现。",
            },
        },
    },
    "rag-vector/unstructured": {
        "taxonomy": [
            {
                "id": "partition",
                "name": "多格式文档拆解（Partition）",
                "description": "把纯文本、网页 HTML、PDF 等杂乱文件自动拆成带类型标签的“文档元素”（如标题、正文、列表项），为知识库入库打底。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["text", "拆解纯文本（TXT）"],
                    ["html", "拆解网页（HTML）"],
                    ["pdf", "拆解 PDF 文档"],
                ],
            },
            {
                "id": "elements",
                "name": "元素清洗、分块与导出",
                "description": "把解析出来的文档元素转成 JSON 字典方便保存、按标题聚合成适合大模型的文本块（Chunk），以及压缩多余空格换行。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["dict", "转字典/JSON"],
                    ["chunk", "按标题智能分块"],
                    ["clean", "清洗多余空白"],
                ],
            },
            {
                "id": "metadata",
                "name": "读取元素来源与类型元数据",
                "description": "查看每个元素被识别成什么类型（标题还是正文），以及它来自哪个文件、哪一页，方便 RAG 问答溯源引用。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["meta", "类别与来源元数据"],
                ],
            },
            {
                "id": "common",
                "name": "环境与可选依赖检测",
                "description": "上线前先探测本机装齐了哪些解析模块（纯文本/网页/PDF），避免跑到一半才因缺系统组件崩溃。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["deps", "可选能力探测"],
                ],
            },
        ],
        "cases": {
            "partition-plain-text": {
                "title": "用 partition_text 把纯文本文件自动拆成“标题 + 正文”元素列表",
                "goal": "普通读文件只能拿到一整坨字符串，分不清哪行是标题、哪行是正文。用 `unstructured` 的 `partition_text` 读取 `.txt` 文件，它会自动按排版规律把文档拆成一个个带类型的元素对象（如 `Title`、`NarrativeText`），直接对接下游 RAG 流水线。",
                "result_summary": "成功解析 `fixtures/sample.txt`，输出元素总数与前 5 条元素的类型名和摘要文本，断言结果非空且包含核心关键词。",
                "explain": [
                    {
                        "target": "partition_text(filename=...) 是什么？",
                        "text": "“Partition（分区拆解）”是 `unstructured` 的核心入口：不管输入什么格式，都统一吐出一个 `Element` 对象列表，省得为每种文件写不同的解析逻辑。",
                    },
                    {
                        "target": "type(e).__name__ 展示自动识别的结构类型",
                        "text": "解析器会根据行长、标点、空行等特征自动判断每段是 `Title`（标题）、`NarrativeText`（叙述正文）还是 `ListItem`（列表项）。",
                    },
                    {
                        "target": "str(e) 直接取元素的纯文本内容",
                        "text": "每个元素对象都实现了字符串转换，直接 `str(e)` 就能拿到它的文字，拼接或入库非常顺手。",
                    },
                ],
                "modify": [
                    {
                        "change": "直接解析内存里的字符串而不是磁盘文件",
                        "how": "把 `filename=...` 换成 `partition_text(text=raw_str)`，适合处理从接口或数据库读出来的文本。",
                    },
                    {
                        "change": "按段落边界切分而不是按空行猜标题",
                        "how": "传入 `paragraph_grouper=...` 自定义合并函数，或先用 `min_partition` 控制最短分段长度。",
                    },
                ],
                "limits": "纯文本本身没有排版标签，`partition_text` 只能靠启发式规则（如短行、无句号）猜测哪行是标题，遇到非标准格式或中英混排时可能会把短正文误判成 `Title`。",
            },
            "partition-html-file": {
                "title": "用 partition_html 解析网页文件，自动剥离标签并保留标题/正文结构",
                "goal": "抓下来的网页到处都是 `<div>`、`<script>` 和导航栏噪音，直接喂给大模型既费钱又干扰回答。用 `partition_html` 可以把 HTML 自动清洗成干净的语义元素列表，原生保留 `<h1>` 标题与 `<p>` 正文的区分。",
                "result_summary": "成功解析 `fixtures/sample.html`，打印元素总数与类别列表（如 `Title`、`NarrativeText`），断言提取文本包含目标关键词。",
                "explain": [
                    {
                        "target": "partition_html(filename=...) 自动去标签",
                        "text": "底层解析 HTML DOM 树，自动过滤掉 `<script>`、`<style>` 等非阅读内容，把可见文字转成结构化的 `Element` 列表。",
                    },
                    {
                        "target": "getattr(e, 'category', ...) 读取元素类别",
                        "text": "HTML 里的 `<h1>`/`<h2>` 会被精准映射为 `Title`，`<p>` 映射为 `NarrativeText`，`<li>` 映射为 `ListItem`，比纯文本猜测靠谱得多。",
                    },
                    {
                        "target": "与 TXT/PDF 保持完全一致的输出接口",
                        "text": "返回的列表结构和 `partition_text` 完全一样，下游的分块、清洗、入库代码一行都不用改。",
                    },
                ],
                "modify": [
                    {
                        "change": "直接传网页 URL 抓取并解析",
                        "how": "把 `filename=...` 换成 `partition_html(url='https://example.com')`（需要网络可达），或先用 `httpx` 拉下 HTML 后传 `text=html_str`。",
                    },
                    {
                        "change": "跳过网页页眉、页脚或侧边栏导航",
                        "how": "传入 `skip_headers_and_footers=True`，或先用 BeautifulSoup 截取 `<main>` / `<article>` 区域再交给 `partition_html`。",
                    },
                ],
                "limits": "`partition_html` 处理的是静态 HTML 源码，无法执行页面里的 JavaScript；如果是前端动态渲染的单页应用（SPA），需要先用 Playwright 渲染出完整 HTML 再解析。",
            },
            "partition-pdf-file": {
                "title": "用 partition_pdf 解析 PDF，并在缺少重型系统依赖时优雅降级",
                "goal": "PDF 解析往往依赖额外的系统组件（如 `pdfminer`、`poppler`、`tesseract` 等），在不同机器上很容易因缺依赖直接崩溃。本案例展示如何用 `strategy='fast'` 快速提取 PDF 元素，并在环境缺少 PDF 扩展包时给出清晰的 `PARTIAL` 提示而不让流水线炸掉。",
                "result_summary": "本机装齐 PDF 依赖时解析 `fixtures/sample.pdf` 并打印元素；若缺少 PDF extras 或系统依赖则走诚实的 `PARTIAL` 降级分支并正常退出。",
                "explain": [
                    {
                        "target": "strategy='fast' 轻量纯文本提取策略",
                        "text": "`partition_pdf` 支持多种策略：`fast` 直接抽 PDF 内嵌文字，速度快、不加载视觉模型；适合电子版 PDF（而非扫描件）。",
                    },
                    {
                        "target": "两层 try/except 区分“未装包”与“缺系统组件”",
                        "text": "第一层捕获 `import` 失败（未安装 `unstructured[pdf]`），第二层捕获运行时异常（如缺 `poppler`/`tesseract` 系统命令），排障时一眼就能定位缺什么。",
                    },
                    {
                        "target": "诚实报告 PARTIAL 而不是静默吞错",
                        "text": "缺少可选依赖时明确打印 `PARTIAL` 与真实异常原因，方便在 CI 或部署脚本里决定是否回退到 `PyMuPDF` 等轻量方案。",
                    },
                ],
                "modify": [
                    {
                        "change": "处理扫描版 PDF 或需要识别复杂双栏表格",
                        "how": "安装完整扩展 `pip install \"unstructured[pdf]\"` 并配好 `poppler`/`tesseract` 后，把 `strategy='fast'` 改为 `strategy='hi_res'` 或 `'ocr_only'`。",
                    },
                    {
                        "change": "按文档页码过滤，只保留第 1～5 页的元素",
                        "how": "解析完成后用 `[e for e in elements if (e.metadata.page_number or 0) <= 5]` 过滤即可。",
                    },
                ],
                "limits": "`unstructured` 的 PDF 解析（尤其是 `hi_res` 和 OCR 模式）对系统级依赖和内存要求较重；如果只需要高速提取普通电子版 PDF 文字，轻量的 `PyMuPDF` 往往更省事。",
            },
            "elements-to-dicts": {
                "title": "把文档元素列表转换成纯字典（dict），方便存成 JSON 或发给接口",
                "goal": "`partition_*` 返回的是 `unstructured` 专属的 Python 对象，没法直接 `json.dumps()` 存盘或通过 HTTP 发给别的微服务。调用每个元素的 `.to_dict()` 方法，就能一键转成标准字典结构，保留类型、文本、唯一 ID 和完整元数据。",
                "result_summary": "解析 `fixtures/sample.txt` 并将所有元素转为字典列表，打印元素个数与首条字典的前 8 个字段键名，断言包含 `text` 或 `type`。",
                "explain": [
                    {
                        "target": "[e.to_dict() for e in elements]",
                        "text": "把每个 `Element` 对象序列化成包含 `type`、`element_id`、`text`、`metadata` 的标准 Python 字典，可直接交给 `json.dump()` 落盘。",
                    },
                    {
                        "target": "保留 element_id 方便增量去重",
                        "text": "字典里自带基于内容生成的 `element_id`，后续往向量库做增量同步时可以直接拿它当主键或做去重判断。",
                    },
                    {
                        "target": "解耦解析阶段与入库阶段",
                        "text": "在大型知识库工程里，通常先把所有文档批量解析并存成 JSON/JSONL 中间件，再由下游任务按需切块和向量化，不用每次改参数都重跑耗时的文档解析。",
                    },
                ],
                "modify": [
                    {
                        "change": "直接写成 JSON 文件，并且以后还能反序列化回 Element 对象",
                        "how": "使用内置工具 `from unstructured.staging.base import elements_to_json, elements_from_json`，可直接文件级读写并还原对象。",
                    },
                    {
                        "change": "导出成 Pandas DataFrame 方便做数据质量统计",
                        "how": "调用 `from unstructured.staging.base import convert_to_dataframe`，一行就能把元素列表变成表格，统计各类元素占比。",
                    },
                ],
                "limits": "转成字典后体积会比纯文本大不少（尤其是开启坐标提取的 PDF 元素，每个元素都会带多边形坐标框），存盘前可根据需要裁剪 `metadata` 里用不到的字段。",
            },
            "chunk-by-title-basic": {
                "title": "按标题把零散文档元素聚合成语义完整的文本块（Chunking）",
                "goal": "做知识库（RAG）时，如果傻傻地按每 500 个字硬切，经常会把标题和它下面的正文劈成两半，导致搜到标题却丢了答案。用 `chunk_by_title` 可以以每个 `Title` 元素为起点，把紧跟其后的正文自然合并成一块，既控制字数又不割裂上下文。",
                "result_summary": "先解析 `fixtures/sample.txt` 再调用 `chunk_by_title`，打印原始元素数、合并后的分块数与首块前 80 字，断言至少产出 1 个块。",
                "explain": [
                    {
                        "target": "chunk_by_title(elements) 做了什么？",
                        "text": "遇到 `Title` 元素就强制开启一个新块，并把后续的 `NarrativeText`、`ListItem` 等依次拼进来，直到遇到下一个标题或达到最大字符上限。",
                    },
                    {
                        "target": "elements 数 vs chunks 数",
                        "text": "原本可能被拆成十几条零散段落的元素，经按标题聚合后往往变成 2～5 个语义完整的大块，直接提升向量检索的命中率。",
                    },
                    {
                        "target": "返回的是 CompositeElement 组合块",
                        "text": "每个 chunk 依然支持 `str(chunk)` 取合并后的完整文本，同时内部还保留了 `chunk.metadata.orig_elements` 用来追溯它是由哪些原始段落拼成的。",
                    },
                ],
                "modify": [
                    {
                        "change": "精确控制每块的最大字数和“太短就合并”的阈值",
                        "how": "传入 `chunk_by_title(elements, max_characters=800, new_after_n_chars=600, combine_text_under_n_chars=200)`，防止出现只有十几个字的碎块。",
                    },
                    {
                        "change": "长段落被强制切开时保留一点前后重叠（Overlap）",
                        "how": "加上参数 `overlap=80`，让超长块被拆分时在相邻块之间保留 80 个字符的上下文衔接。",
                    },
                ],
                "limits": "`chunk_by_title` 非常依赖上游解析器正确识别出了 `Title`；如果文档本身没有标题或标题识别不准，它就会退化成普通的按字数上限切块。",
            },
            "clean-extra-whitespace": {
                "title": "一键压缩乱七八糟的多余空格、制表符和连续空行",
                "goal": "从网页、PDF 或老文档里抽出来的文字经常夹杂着一长串空格、`\\t` 制表符和连续空行，不仅看着别扭，还会白白浪费大模型的 Token 额度。用 `clean_extra_whitespace` 一行就能把所有连续空白压缩成单个标准空格。",
                "result_summary": "将 `'Hello   world\\n\\n\\tGallery'` 清洗为 `'Hello world Gallery'`，断言不再包含双空格且保留核心词。",
                "explain": [
                    {
                        "target": "clean_extra_whitespace(raw) 的压缩规则",
                        "text": "它会把文本中所有连续的空格、换行符（`\\n`）和制表符（`\\t`）统一折叠成一个普通的半角空格，并去掉首尾多余空白。",
                    },
                    {
                        "target": "为什么在向量化之前做空白清洗？",
                        "text": "多余的空白和换行既会稀释文本块的有效字数，也可能影响 Embedding 模型和关键词匹配；清洗后同样预算下能塞进更多有效信息。",
                    },
                    {
                        "target": "属于 unstructured.cleaners 独立清洗工具箱",
                        "text": "不需要走完整的 `partition` 流程，任何从别处拿到的脏字符串都可以直接调用它做轻量清洗。",
                    },
                ],
                "modify": [
                    {
                        "change": "把整个清洗流水线串起来（去项目符号、去尾随标点、去多余空白）",
                        "how": "引入 `from unstructured.cleaners.core import clean`，调用 `clean(text, extra_whitespace=True, dashes=True, bullets=True)` 一次性做多项清洗。",
                    },
                    {
                        "change": "直接原地清洗已解析出的 Element 对象",
                        "how": "每个元素都自带 `.apply()` 方法，循环 `for e in elements: e.apply(clean_extra_whitespace)` 就能直接更新元素里的文字。",
                    },
                ],
                "limits": "`clean_extra_whitespace` 会把所有换行符也变成空格，因此如果你需要保留段落换行结构或 Markdown 代码块缩进，请不要直接对整篇文档使用它，而应只对单个段落或摘要调用。",
            },
            "element-metadata-fields": {
                "title": "读取每个元素的类别（category）和来源元数据（文件名/页码）",
                "goal": "做企业知识库问答时，用户不仅要看答案，还要问“这句话出自哪份文档、第几页？”。`unstructured` 在解析时会自动给每个元素挂上 `category`（类别）和 `metadata`（来源信息），本案例演示如何安全地把它们读出来。",
                "result_summary": "解析 `fixtures/sample.html`，打印前 5 个元素的 `category`、类名和来源字段（文件名或页码），断言存在有效类别。",
                "explain": [
                    {
                        "target": "e.category 与 type(e).__name__",
                        "text": "`category` 是标准化的元素类别名（如 `'Title'`、`'NarrativeText'`），方便你按类别做过滤——比如只把正文入库，或者把标题抽出来当章节标签。",
                    },
                    {
                        "target": "e.metadata 来源元数据对象",
                        "text": "里面记录了 `filename`（原文件名）、`filetype`（MIME 类型）、`page_number`（页码，PDF/PPT 等分页文档才有）、`languages`（语种）等溯源字段。",
                    },
                    {
                        "target": "用 getattr(..., None) 防御式读取",
                        "text": "不同格式文档拥有的元数据字段不完全一样（比如 HTML 没有页码，纯内存文本没有文件名），用 `getattr` 带默认值可以避免触发 `AttributeError`。",
                    },
                ],
                "modify": [
                    {
                        "change": "一次性查看某个元素到底带了哪些非空元数据",
                        "how": "调用 `e.metadata.to_dict()`，它会只返回当前元素实际存在且非空的元数据键值对，排查字段名最直观。",
                    },
                    {
                        "change": "把 `category` 和 `filename` 一起写进向量数据库的过滤字段",
                        "how": "入库前组装 `{'source': e.metadata.filename, 'category': e.category, 'page': e.metadata.page_number or 0}`，问答时就能按文件或页码精准过滤和引用。",
                    },
                ],
                "limits": "HTML 和纯文本文件天生没有“页码”概念，因此 `page_number` 为 `None`；如果需要获取父级标题归属关系（`parent_id`），需确保上游解析器已正确识别出标题层级。",
            },
            "deps-capability-probe": {
                "title": "启动前探测本机装齐了哪些文档解析模块（TXT/HTML/PDF/分块/清洗）",
                "goal": "`unstructured` 是一个“按需装插件”的大工具箱：默认只装轻量文本/HTML 解析，PDF、Word、OCR 都要单独装 extras 扩展。上线或写脚本前先用 `importlib` 跑一遍能力自检，能提前知道这台机器支持哪些格式、缺什么依赖。",
                "result_summary": "探测 `text`、`html`、`pdf`、`chunk`、`clean` 五个模块的可导入状态并打印字典，断言基础的 `text` 和 `html` 均正常可用。",
                "explain": [
                    {
                        "target": "importlib.import_module(mod) 动态试探",
                        "text": "按模块路径字符串尝试导入，成功返回 `'ok'`，失败则捕获异常并返回 `'missing:异常类型'`，不会因为某个可选格式没装就让整个程序崩溃。",
                    },
                    {
                        "target": "核心能力 vs 重型可选能力",
                        "text": "`partition.text`、`partition.html`、`chunking.title`、`cleaners.core` 属于轻量核心；`partition.pdf` 则往往依赖额外的 `pdfminer`/`unstructured-inference` 等扩展。",
                    },
                    {
                        "target": "适合放在服务启动健康检查（Health Check）里",
                        "text": "在文件上传服务启动时跑一遍这个探测表，就能动态决定前端允许用户上传哪些格式，或者自动把 PDF 路由到备用解析器。",
                    },
                ],
                "modify": [
                    {
                        "change": "顺便探测 Word（docx）、PPT（pptx）和 Excel（xlsx）解析器是否可用",
                        "how": "在 `mods` 字典里追加 `'docx': 'unstructured.partition.docx'`、`'pptx': 'unstructured.partition.pptx'` 和 `'xlsx': 'unstructured.partition.xlsx'`。",
                    },
                    {
                        "change": "除了 Python 包，再检查系统是否安装了 PDF/OCR 命令行依赖",
                        "how": "用 `shutil.which('pdftoppm')` 和 `shutil.which('tesseract')` 检查 Poppler 与 Tesseract 是否在系统 PATH 中。",
                    },
                ],
                "limits": "模块能成功 `import` 只说明 Python 代码存在，并不绝对保证底层系统命令行工具（如 `poppler`、`tesseract`、`libreoffice`）也已就位；真正处理 PDF/OCR 前仍需配合一次小样例实测。",
            },
        },
    },
    "data-validation/instructor": {
        "taxonomy": [
            {
                "id": "extract",
                "name": "让大模型直接输出可靠的数据对象",
                "description": "不再手写正则或祈祷大模型别输出多余废话——直接把非结构化文本抽成通过校验的 Pydantic 对象（单条记录、嵌套发票、多人列表、固定分类）。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["single", "抽取单条信息"],
                    ["nested", "抽取嵌套复杂单据"],
                    ["multi", "一次抽取多条列表"],
                    ["classify", "固定选项分类打标"],
                ],
            },
            {
                "id": "validate-retry",
                "name": "格式不对自动打回让模型重写",
                "description": "大模型偶尔漏字段或违反业务规则时，Instructor 自动把具体报错反馈给模型，在限定次数内重试直到合规。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["feedback", "报错反馈与自动重试"],
                ],
            },
            {
                "id": "stream",
                "name": "流式输出结构化结果（边生成边展示）",
                "description": "不用傻等整段 JSON 全部生成完：既可以像打字机一样逐字段填满界面（partial），也可以每抽出一条记录就立刻吐出来处理（iterable）。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["partial", "逐字段实时填充"],
                    ["iterable", "逐条吐出列表记录"],
                ],
            },
            {
                "id": "client-setup",
                "name": "接入任意兼容接口与协议模式切换",
                "description": "用通用环境变量接各类 OpenAI 兼容网关，并搞懂底层 `TOOLS`（函数调用）和 `JSON` 两种结构化输出模式的区别。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["openai-env", "接 OpenAI 兼容网关"],
                    ["mode", "TOOLS 与 JSON 模式对比"],
                ],
            },
        ],
        "cases": {
            "extract-basic-user-info": {
                "title": "从一句自我介绍里精准抽出姓名、年龄和城市（不再手写 JSON 解析）",
                "goal": "以前让大模型返回 JSON，总得自己写 `json.loads`、去 Markdown 代码块、再挨个检查字段缺没缺。用 `instructor.from_openai` 包装客户端并传入 `response_model=UserInfo`，大模型会直接返回一个字段齐全、类型已校验好的 Python 对象。",
                "result_summary": "返回校验通过的 `UserInfo(name='李雷', age=28, city='杭州')`；底层请求自动注入名为 `UserInfo` 的工具定义，必填字段为 `age`、`name`。",
                "explain": [
                    {
                        "target": "instructor.from_openai(client) 零侵入增强",
                        "text": "它不会替换掉你原来的 OpenAI 客户端，只是在外层包了一层增强，让 `chat.completions.create` 多出一个 `response_model` 参数。",
                    },
                    {
                        "target": "Pydantic 模型自动变成 JSON Schema 喂给模型",
                        "text": "你用 Python 写的 `UserInfo` 类（字段名、类型、是否可选、字段说明）会被自动翻译成工具 Schema 塞进请求里，模型必须按这个图纸交卷。",
                    },
                    {
                        "target": "拿到的是现成的 Python 实例而不是字符串",
                        "text": "返回结果直接支持 `user.name`、`user.age`（已经是整数 `int` 而不是字符串 `'28'`），省掉所有手工拆包和类型转换。",
                    },
                ],
                "modify": [
                    {
                        "change": "给每个字段加上中文描述，显著提高大模型抽取准确率",
                        "how": "用 `Field(description='用户的中文全名，不含称呼')` 标注每个字段，Instructor 会把这些说明直接写进 Schema 提示模型。",
                    },
                    {
                        "change": "同时拿到原始 API 响应（例如查看本次消耗了多少 Token）",
                        "how": "把 `create(...)` 换成 `user, completion = client.chat.completions.create_with_completion(...)`，就能同时拿到业务对象和 `completion.usage`。",
                    },
                ],
                "limits": "本地无 API Key 时本案例通过 Mock（本地模拟响应）跑通，只能验证 Schema 注入与解析流程本身正确，不能代表真实大模型在复杂噪声文本上的抽取准确率。",
            },
            "extract-nested-invoice": {
                "title": "用多层嵌套模型抽取一张发票（含日期、币种枚举与 Python 本地算总额）",
                "goal": "真实业务单据（如发票、订单、简历）往往是“对象套对象、对象套列表”的复杂结构。用多层 Pydantic 模型定义 `Buyer`、`Address`、`LineItem` 和 `Invoice`，把日期和币种变成强类型对象，同时坚持一条黄金原则：让大模型负责抽单价和数量，金额合计交给 Python 自己算！",
                "result_summary": "抽取出包含 `buyer.address` 与 2 条商品明细的 `Invoice`；`issue_date` 自动转为 `date(2026, 3, 15)`，`currency` 为枚举 `CNY`，Python 本地计算合计 `2397.50`。",
                "explain": [
                    {
                        "target": "多层嵌套模型（Invoice → Buyer → Address + list[LineItem]）",
                        "text": "Pydantic 会递归展开所有子模型生成完整的嵌套 JSON Schema，一次请求就能把抬头、地址和多行商品明细整整齐齐抽出来。",
                    },
                    {
                        "target": "date 与 Enum 自动做类型约束",
                        "text": "模型输出 `'2026-03-15'` 会被自动解析为 Python `datetime.date` 对象；币种被锁死在 `Currency` 枚举里，杜绝出现 `'人民币'`、`'RMB'`、`'CNY'` 五花八门的脏值。",
                    },
                    {
                        "target": "金额合计在 Python 里算（@property 或方法）",
                        "text": "大模型做小数乘法和加总经常算错，最稳的做法是只让它抽每行的数量和单价，总价通过 Python 属性实时计算，做到 100% 精确。",
                    },
                ],
                "modify": [
                    {
                        "change": "给单价和数量加上业务边界校验（防止抽出负数）",
                        "how": "在 `LineItem` 里写 `qty: int = Field(gt=0)`、`unit_price: float = Field(ge=0)`，一旦模型抽成负数就会触发校验并自动重试。",
                    },
                    {
                        "change": "允许发票里某些非关键字段（如税号、备注）缺失而不报错",
                        "how": "把对应字段声明为 `Optional[str] = None`，并加说明 `'若原文未提及请返回 null，不要编造'`。",
                    },
                ],
                "limits": "模型嵌套层级越深、字段越多，小参数大模型越容易漏字段或张冠李戴；生产中建议配合 `max_retries=2`～`3`，并在有真实 API Key 时用实际单据集做抽样测评。",
            },
            "extract-list-contacts": {
                "title": "从一段会议纪要里一次抽出多个联系人（List 写法 vs 包装模型对比）",
                "goal": "一段文字里往往不止出现一个人或一件事，甚至可能“一个人也没有”。本案例对比两种抽取多条记录的写法：`response_model=list[Contact]`（省事快捷）和自定义包装类 `Directory(contacts=...)`（字段可控），并验证空文本会稳稳返回空列表 `[]`。",
                "result_summary": "两种写法均成功抽出王芳、陈伟、刘洋 3 位联系人，无联系人文本均返回 `[]`；`list[Contact]` 写法底层自动生成的工具名为 `IterableContact`。",
                "explain": [
                    {
                        "target": "response_model=list[Contact] 快捷写法",
                        "text": "因为 JSON Schema 顶层通常需要是对象（Object）而不是数组，Instructor 在背后悄悄帮你包了一层 `IterableContact` 模型，拿到结果后再自动拆回普通 Python 列表。",
                    },
                    {
                        "target": "自定义包装模型 Directory(contacts: list[Contact])",
                        "text": "自己显式定义一个外层容器类，字段名、描述和附带字段（比如顺便抽出 `meeting_topic` 会议主题）全由你掌控，可读性和稳定性更好。",
                    },
                    {
                        "target": "空文本边界测试（不编造幻觉数据）",
                        "text": "当原文里根本没提任何人时，确认返回空列表 `[]` 而不是让模型硬编一个“张三”，这是多实体抽取上线前必测的边界用例。",
                    },
                ],
                "modify": [
                    {
                        "change": "顺手在包装模型里加一个 `total_found` 或 `summary` 字段",
                        "how": "在 `Directory` 类里多加一个 `summary: str = Field(description='一句话概括纪要内容')`，一次调用同时完成摘要和人名抽取。",
                    },
                    {
                        "change": "限制最多只抽取前 10 条重要联系人",
                        "how": "把字段写成 `contacts: list[Contact] = Field(max_length=10)`，超出数量时 Pydantic 会自动拦下。",
                    },
                ],
                "limits": "`list[Contact]` 快捷写法内部自动包装的字段名（如 `tasks`）属于库的实现细节，不同版本可能变动；如果需要长期稳定可控的 Schema 契约，优先用自定义包装模型。",
            },
            "enum-classify-ticket": {
                "title": "客服工单自动分类：锁死固定枚举类别 + 输出置信度与中文理由",
                "goal": "做工单路由、情绪分析或内容审核时，最怕大模型自由发挥（让你分 4 类它自己发明第 5 类）。把分类字段定义成 `Enum` 枚举，再配上一个置信度和一句中文理由，既能 100% 保证下游 `if/elif` 路由不出错，又方便人工复核。",
                "result_summary": "工单被准确归类为 `TicketCategory.billing`，置信度 `0.86` 并附带中文理由；请求 Schema 中明确限定了 4 个枚举取值。",
                "explain": [
                    {
                        "target": "class TicketCategory(str, Enum) 锁死可选值",
                        "text": "继承 `str` 和 `Enum` 后，生成的 JSON Schema 会带上 `enum: ['billing', 'technical', 'account', 'other']`，强迫模型只能从这 4 个选项里挑一个。",
                    },
                    {
                        "target": "附带 rationale（分类理由）字段的妙用",
                        "text": "让模型在输出类别的同时写出简短判断依据，既相当于隐式的“先思考再分类（Chain-of-Thought）”，也能在误判时帮运营一眼看出原因。",
                    },
                    {
                        "target": "confidence 置信度用于低分转人工",
                        "text": "用 `Field(ge=0.0, le=1.0)` 限制置信度范围，业务上可以对低于 0.7 的工单自动标黄转人工复核。",
                    },
                ],
                "modify": [
                    {
                        "change": "支持一条工单同时打多个标签（多标签分类）",
                        "how": "把 `category: TicketCategory` 改成 `categories: list[TicketCategory] = Field(min_length=1)`。",
                    },
                    {
                        "change": "在理由里要求模型引用原工单里的关键证据词",
                        "how": "在 `rationale` 字段描述中写明 `'用一句中文说明归类依据，并引用原文中的关键词'`，并把 `rationale` 放在 `category` 字段前面定义。",
                    },
                ],
                "limits": "枚举粒度过粗会导致大量工单掉进 `other`，过细则容易让模型摇摆不定；另外模型自报的 `confidence` 只是主观估计值，不是统计学上严格校准过的概率，不能直接拿来做高风险精算。",
            },
            "validation-retry-feedback": {
                "title": "校验失败自动打回重写：缺姓氏 → 把报错喂回模型 → 第二次成功",
                "goal": "有些业务规则光靠类型定义拦不住（比如“姓名必须包含名和姓”、“结束日期必须晚于开始日期”）。用 Pydantic 的 `field_validator` 写好自定义规则，配合 `max_retries=2`，一旦大模型输出不合格，Instructor 会自动把报错信息发回给模型让它照着改。",
                "result_summary": "Mock 下第 1 次返回 `name='Tom'` 被校验器拦下，Instructor 将错误 `Name must include first and last name` 反馈给模型，第 2 次返回 `Tom Smith` 通过校验（共发起 2 次请求）。",
                "explain": [
                    {
                        "target": "@field_validator 自定义业务规则",
                        "text": "在模型类里写普通的 Python 校验函数，不满足条件就 `raise ValueError('具体改正指引')`，所有复杂逻辑都能卡死在入口。",
                    },
                    {
                        "target": "max_retries=2 触发“报错反馈循环”",
                        "text": "与普通网络重试不同，Instructor 重试时会把刚才的 `ValidationError` 拼进新的 `messages` 对话历史里，相当于老师批改作业后写上评语让学生订正。",
                    },
                    {
                        "target": "错误信息本身就是给模型看的 Prompt",
                        "text": "报错写得越具体（例如 `'必须包含空格分隔的名和姓'`），模型第二次一次改对的概率就越高。",
                    },
                ],
                "modify": [
                    {
                        "change": "加上更复杂的跨字段校验（比如检查结束时间晚于开始时间）",
                        "how": "使用 Pydantic v2 的 `@model_validator(mode='after')` 同时检查 `self.start_date` 和 `self.end_date`，不合规时抛出清晰提示。",
                    },
                    {
                        "change": "用 Tenacity 精细控制重试等待时间而不是立刻连发",
                        "how": "把整数 `max_retries=2` 换成 `Retrying(stop=stop_after_attempt(3), wait=wait_fixed(1))`，兼顾校验重试和限流退避。",
                    },
                ],
                "limits": "每次重试都会重新发送上下文并成倍消耗 Token 和耗时；如果报错信息写得含糊不清（例如只写 `'invalid'`），模型很可能连续撞墙白白烧钱，务必把报错写具体且可操作。",
            },
            "stream-partial-user": {
                "title": "流式逐字段填充（create_partial）：不用等整段生成完，前端先亮出来",
                "goal": "大模型要抽一个包含十几项的长表单时，用户盯着白屏干等 5 秒体验很差。用 `client.create_partial(...)` 开启流式结构化输出，每吐出几个字就会给你一个“半成品对象快照”，先解析出来的字段立刻渲染到页面，还没生成的先保持 `None`。",
                "result_summary": "流式产出多个中间快照：早期 `city` 仍为 `None`，随着数据到达最终 `name`/`age`/`city` 全部填满；底层请求开启 `stream=True`。",
                "explain": [
                    {
                        "target": "create_partial(...) 边收流边修补 JSON",
                        "text": "大模型流式吐出的 JSON 一开始是残缺不闭合的，Instructor 会在本地实时补全括号并解析成部分填充的 Pydantic 对象（Partial 模型）。",
                    },
                    {
                        "target": "未到达的字段暂时为 None",
                        "text": "在循环 `for partial in stream:` 里，前端可以直接渲染所有非 `None` 字段，让用户看到姓名、年龄、城市依次跳出来。",
                    },
                    {
                        "target": "最后一个快照就是完整校验结果",
                        "text": "循环结束后的最后一条对象包含全部字段，既获得了丝滑的打字机交互体验，又没丢掉结构化类型安全。",
                    },
                ],
                "modify": [
                    {
                        "change": "配合 Streamlit 或 SSE 接口实时推给浏览器",
                        "how": "在 `for partial in stream:` 循环里每次把 `partial.model_dump(exclude_none=True)` 刷到页面占位容器或通过 SSE 推给前端。",
                    },
                    {
                        "change": "对超长文章总结时，把“一句话结论”字段排在模型最前面",
                        "how": "把 `tldr: str` 写在类定义第一行，大模型就会最先生成它，用户在 0.5 秒内就能先看到核心结论。",
                    },
                ],
                "limits": "并非所有大模型供应商或协议模式都支持 `partial` 流式解析；如果中间的 API 网关自己把整段流缓冲完才一次性吐出，中间快照就会退化成只收到最后一次。",
            },
            "stream-iterable-users": {
                "title": "流式逐条产出列表（create_iterable）：每抽出一个人就立刻处理一条",
                "goal": "要从长文档里一口气抽 20 条联系人或 50 道题时，如果等全部生成完才开始写库或发通知，延迟太高。用 `create_iterable` 配合 `stream=True`，模型每完整吐出一条 `User` 记录就会立刻 `yield` 出来，边抽边落库。",
                "result_summary": "在流式响应过程中依次 `yield` 出王安、陈丽、赵强 3 位完整 `User` 对象，底层请求确认开启 `stream=True`。",
                "explain": [
                    {
                        "target": "create_iterable vs create_partial 的核心区别",
                        "text": "`create_partial` 针对单个大对象，吐出“字段还在慢慢填的半成品”；`create_iterable` 针对列表，每次吐出的都是**已经完整的单条记录**，拿到就能直接入库。",
                    },
                    {
                        "target": "流式边解析边消费，降低首条结果延迟（TTFB）",
                        "text": "哪怕总列表要生成 15 秒，第 1 条记录往往 1 秒多就能 `yield` 出来，下游 UI 列表或异步队列马上就能动起来。",
                    },
                    {
                        "target": "每条产出对象都经过完整 Pydantic 校验",
                        "text": "只有当某条记录的 JSON 对象闭合且通过 `User` 模型校验后才会被 `yield`，不会把残缺半条塞进你的数据库。",
                    },
                ],
                "modify": [
                    {
                        "change": "在异步服务（FastAPI）里用 `async for` 逐条消费",
                        "how": "用 `instructor.from_openai(AsyncOpenAI())` 创建异步客户端，然后 `async for user in client.chat.completions.create_iterable(...)`。",
                    },
                    {
                        "change": "把已成功产出的记录实时写入列表，防止中途断流前功尽弃",
                        "how": "在 `for user in stream:` 里每收到一条就立刻 `saved.append(user)` 或写库，并外层捕获 `IncompleteOutputException` 保留已完成部分。",
                    },
                ],
                "limits": "如果响应在半条记录处因达到 `max_tokens` 或网络断开而截断，会抛出 `IncompleteOutputException`；不过在这之前已经 `yield` 出来的完整记录通常仍可正常保留使用。",
            },
            "openai-compatible-env": {
                "title": "用三件套环境变量把 Instructor 接到任意 OpenAI 兼容网关",
                "goal": "国内开发经常用 DeepSeek、硅基流动、OneAPI、Ollama 或公司自建代理，不想把密钥和地址写死在代码里。按 `OPENAI_API_KEY`、`OPENAI_BASE_URL`、`OPENAI_MODEL` 三个通用环境变量组装客户端再交给 `from_openai`，一套代码就能在各大平台间无缝切换。",
                "result_summary": "探测三件套环境变量，成功抽取 `Contact(name='韩梅梅', email='han@example.com')`，请求中的 `model` 字段严格等于 `OPENAI_MODEL`（默认 `gpt-4o-mini`）。",
                "explain": [
                    {
                        "target": "OPENAI_API_KEY / OPENAI_BASE_URL / OPENAI_MODEL 约定",
                        "text": "几乎所有兼容 OpenAI 协议的网关和本地服务都只需改 `base_url` 和 `model` 就能接入；用环境变量注入既安全（不进 Git），又方便在开发/生产环境间切换。",
                    },
                    {
                        "target": "先组装原生 OpenAI(...)，再套 instructor.from_openai(...)",
                        "text": "超时设置、代理、自定义请求头、网关地址全在原生 `OpenAI(...)` 里配好，Instructor 会原封不动继承这些传输配置。",
                    },
                    {
                        "target": "无 Key 时明确降级为本地 Mock",
                        "text": "案例脚本检查到未配置密钥时会自动走本地 Mock 响应，保证教学和 CI 离线也能跑通，同时清楚打印当前模式避免误以为连上了真服务。",
                    },
                ],
                "modify": [
                    {
                        "change": "一键切换到本地 Ollama 或 DeepSeek 接口",
                        "how": "终端执行 `export OPENAI_BASE_URL=http://localhost:11434/v1 OPENAI_API_KEY=ollama OPENAI_MODEL=qwen2.5:7b` 再运行，一行代码都不用改。",
                    },
                    {
                        "change": "遇到某些只支持 JSON 模式的兼容网关时指定 Mode",
                        "how": "把 `instructor.from_openai(raw)` 改成 `instructor.from_openai(raw, mode=instructor.Mode.JSON)`。",
                    },
                ],
                "limits": "各家厂商号称的“OpenAI 兼容”通常只保证基础对话接口形态一致；对 Function Calling（`tools`）、`json_object` 和流式结构化的支持细节差异很大，切新网关后务必跑一遍实测。",
            },
            "mode-json-vs-tools": {
                "title": "同一套抽取代码，对比 Mode.TOOLS 和 Mode.JSON 两种底层协议的区别",
                "goal": "同样是让 Instructor 抽一本书的信息，为什么有些模型用默认模式报错，换个 `mode=Mode.JSON` 马上就好了？本案例并排跑两种模式，让你一眼看懂它们发给大模型的底层 HTTP 请求到底差在哪。",
                "result_summary": "两种 Mode 抽出完全相同的 `Book` 对象；底层抓包显示 `Mode.TOOLS` 请求带 `tools`/`tool_choice`，而 `Mode.JSON` 带 `response_format={'type': 'json_object'}` 且不含 `tools`。",
                "explain": [
                    {
                        "target": "Mode.TOOLS（默认模式，走函数调用）",
                        "text": "Instructor 把你的 Pydantic 模型伪装成一个必须调用的函数（`tools` + `tool_choice`），大模型按函数参数格式填表返回；OpenAI、Claude 等旗舰模型上最稳。",
                    },
                    {
                        "target": "Mode.JSON（走 JSON 输出模式）",
                        "text": "不传 `tools`，而是把 JSON Schema 塞进系统提示词里，同时设置 `response_format={'type': 'json_object'}` 强制模型吐纯 JSON；很多开源/本地模型不支持工具调用时，切它就能救命。",
                    },
                    {
                        "target": "业务层代码零改动",
                        "text": "除了创建客户端时改一个 `mode=` 参数，后面的 `response_model=Book`、字段校验和返回值用法完全一模一样。",
                    },
                ],
                "modify": [
                    {
                        "change": "如果连 `response_format` 都不支持的老模型或本地小模型怎么办？",
                        "how": "可以试试 `mode=instructor.Mode.MD_JSON`，它会让模型把 JSON 包在 Markdown 代码块里输出再自动提取。",
                    },
                    {
                        "change": "使用 OpenAI 最新严格结构化输出（Structured Outputs）",
                        "how": "在支持 `strict` 模式的 GPT-4o 系列上可选 `mode=instructor.Mode.TOOLS_STRICT`，由服务端采样层直接约束 Schema 合规。",
                    },
                ],
                "limits": "不同模型对协议的擅长程度截然不同（有的开源模型 `tools` 很差但 `json_object` 很稳，有的相反）；切换 `Mode` 后，建议把校验重试和流式案例也一并重新验证一遍。",
            },
        },
    },
    "data-validation/tiktoken": {
        "taxonomy": [
            {
                "id": "encoding",
                "name": "选对分词器与横向对比开销",
                "description": "不同代际的大模型“切词尺子”（Encoding）不一样：先学会按模型名选对尺子，再直观对比新老分词器对中英文的省钱幅度。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["select", "按模型选对分词器"],
                    ["compare", "新老分词器开销对比"],
                ],
            },
            {
                "id": "tokens",
                "name": "文本转 Token、透视切分与特殊标记",
                "description": "把文字变成数字 ID 再还原回来，逐个查看一句话被切成了哪些碎片，以及安全处理或扩展特殊控制标记。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["roundtrip", "编码与解码还原"],
                    ["inspect", "透视每个 Token 碎片"],
                    ["special", "安全处理特殊 Token"],
                    ["custom", "扩展自定义特殊标记"],
                ],
            },
            {
                "id": "budget",
                "name": "精确计数、安全截断与按预算切块",
                "description": "上线前必备的成本与上下文护栏：给任意文本数 Token、不截出乱码地裁剪超长文本、批量装箱统计，以及按 Token 窗口切块。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["count", "安全统计 Token 数"],
                    ["truncate", "不乱码截断到预算"],
                    ["batch", "批量文档统计与装箱"],
                    ["chunk", "按 Token 带重叠切块"],
                ],
            },
            {
                "id": "chat",
                "name": "对话消息总开销估算与历史裁剪",
                "description": "发给聊天接口的消息列表除了正文还有隐藏封装开销：学会按公式估算整轮对话的 Prompt Token，并在超限时自动裁剪旧对话。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["estimate", "估算对话 Prompt 开销"],
                    ["trim", "按预算裁剪聊天历史"],
                ],
            },
            {
                "id": "ops",
                "name": "词表缓存与内网离线部署",
                "description": "搞懂 tiktoken 首次运行为什么要联网下词表，以及如何提前缓存打包，让无外网的内网服务器照样稳定运行。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["cache", "离线缓存与内网部署"],
                ],
            },
        ],
        "cases": {
            "basic-encoding-for-model": {
                "title": "按模型名自动选出对应的分词器，遇到新模型或未知模型稳妥兜底",
                "goal": "给文本算 Token 前，最容易踩的坑就是拿错了尺子——比如用旧的 GPT-4 分词器去算 GPT-4o 的账单。用 `tiktoken.encoding_for_model(model)` 可以自动匹配对应编码，再包一层 `KeyError` 兜底，遇到映射表里还没收录的新模型也不会直接崩溃。",
                "result_summary": "打印「模型 → 编码名 → 来源」对照表（如 `gpt-4o → o200k_base`、`gpt-4 → cl100k_base`），并演示未知模型优雅回退到兜底编码。",
                "explain": [
                    {
                        "target": "encoding_for_model(model) 自动查表",
                        "text": "不用死记硬背哪个模型配哪套词表：`gpt-4o` 系列自动对应最新的 `o200k_base`，`gpt-4`/`text-embedding-3-small` 对应 `cl100k_base`。",
                    },
                    {
                        "target": "捕获 KeyError 回退到 get_encoding('o200k_base')",
                        "text": "OpenAI 发布新模型名时，本地旧版 `tiktoken` 的内置映射表可能还没更新；包一层 `try/except KeyError` 回退到默认编码，线上服务就不会因为换了个新模型名而挂掉。",
                    },
                    {
                        "target": "区分“精确匹配”与“兜底估算”",
                        "text": "脚本顺带记录了每个结果的来源（`exact` 还是 `fallback`），方便你在日志里发现并及时升级 `tiktoken` 版本。",
                    },
                ],
                "modify": [
                    {
                        "change": "给公司内部代理的别名（如 `my-gpt4o`）加上自定义映射",
                        "how": "在调用 `encoding_for_model` 之前先查一层自己的字典 `ALIASES = {'my-gpt4o': 'o200k_base'}`，命中就直接 `get_encoding`。",
                    },
                    {
                        "change": "缓存编码器实例避免重复初始化",
                        "how": "虽然 `tiktoken` 内部自带缓存，但把自己的封装函数加上 `@functools.lru_cache` 能让高频计数路径更利落。",
                    },
                ],
                "limits": "模型映射表随 `tiktoken` 版本更新，新模型发布后仍需升级库版本才能精准识别；对于 Claude、Gemini、Llama 等非 OpenAI 模型，用 `tiktoken` 计数只能当个粗略量级参考，不能当精确账单。",
            },
            "compare-encodings-on-text": {
                "title": "横向对比四代分词器（r50k / p50k / cl100k / o200k），看新词表到底多省钱",
                "goal": "常听说 GPT-4o 用的 `o200k_base` 词表更大、对中文和代码更省 Token，到底能省多少？把同一组英文、中文、日文、代码、Emoji 和长数字喂给四代分词器横向一比，数字差距一目了然。",
                "result_summary": "打印 4 种编码的词表大小、6 类文本的 Token 对比表与总计比例，并展示同一句话在不同编码下的 Token ID 完全不同。",
                "explain": [
                    {
                        "target": "词表扩容：从 5 万（r50k）到 20 万（o200k）",
                        "text": "词表越大，常见汉字、词组和代码片段就越容易被合并成单个 Token，而不是拆成两三个碎字节，从而直接减少计费 Token 数。",
                    },
                    {
                        "target": "中文、日文与 Emoji 收益最明显",
                        "text": "在早期 `r50k_base` 里一个汉字常占 2～3 个 Token，到了 `o200k_base` 往往只要 1 个左右，同样字数的中文文档成本几乎腰斩。",
                    },
                    {
                        "target": "不同编码的 Token ID 互不通用",
                        "text": "同一句话用 `cl100k_base` 编出来的数字 ID 绝对不能交给 `o200k_base` 去解码，否则会解出一堆牛头不对马嘴的乱码。",
                    },
                ],
                "modify": [
                    {
                        "change": "拿你自己业务的真实文档测算切换模型后的 Token 节省比例",
                        "how": "把示例里的 6 条测试文本替换成你实际的客服记录或知识库片段，就能算出切到 `gpt-4o` 后大概省多少比例。",
                    },
                    {
                        "change": "顺便比较不同编码下的字符/Token 换算经验值",
                        "how": "额外打印 `len(text) / len(tokens)`，为后续做粗略预算估算积累针对自己语料的经验系数。",
                    },
                ],
                "limits": "本示例只用了 6 段短文本做直观展示，省出来的百分比只代表这 6 段话，不能直接外推成所有中文或代码语料的通用统计结论；且未纳入 `p50k_edit` 与 `o200k_harmony`。",
            },
            "basic-encode-decode-roundtrip": {
                "title": "文本与 Token ID 互转，搞懂为什么半个汉字/Emoji 解码会变问号",
                "goal": "很多初学者以为“一个 Token 就是一个完整的字或词”，结果一做切片解码就蹦出 ``（乱码替换符）。本案例通过英文、中文、Emoji 和代码的编码再解码往返，让你亲眼看到一个字符是如何被拆成多个字节级 Token 的。",
                "result_summary": "4 类文本完整往返还原 100% 一致；复合 Emoji `👍🏽` 被拆成 3 个 Token，只解前 2 个时默认模式出现替换符 `U+FFFD`，`errors='strict'` 模式抛出 `UnicodeDecodeError`。",
                "explain": [
                    {
                        "target": "encode() 转整数列表，decode() 完整还原",
                        "text": "完整的一串 Token ID 经过 `enc.decode(ids)` 可以一字不差地还原回原始字符串，包括换行、中文和复合表情。",
                    },
                    {
                        "target": "单个 Token 可能只代表半个 UTF-8 字符",
                        "text": "BPE 分词器底层操作的是 UTF-8 字节流；像带肤色修饰的 `👍🏽` 或生僻汉字占多个字节，如果强行从中间截断只解前几个 Token，字节拼不成合法字符就会变成 ``（`U+FFFD`）。",
                    },
                    {
                        "target": "errors='replace'（默认）vs errors='strict'",
                        "text": "默认遇到残缺字节会悄悄替换成 `` 不报错；设为 `errors='strict'` 会在解码残缺字符时立刻抛出 `UnicodeDecodeError`，适合用来检测截断 Bug。",
                    },
                ],
                "modify": [
                    {
                        "change": "查看底层原始字节而不强行转成字符串",
                        "how": "调用 `enc.decode_bytes(ids)`，直接拿到 `bytes` 对象，方便在字节层面做安全边界判断。",
                    },
                    {
                        "change": "在做流式输出或截断时避免前端闪现 `` 乱码",
                        "how": "流式场景改用字节缓冲区攒够完整 UTF-8 字符再输出，截断场景参考「不乱码截断到预算」案例。",
                    },
                ],
                "limits": "本案例的数值以 `o200k_base` 为准；换到 `cl100k_base` 或其他编码时，同一段文字拆分出的 Token 数量和 ID 都会不同。",
            },
            "inspect-token-pieces": {
                "title": "透视一句话被切成了哪些 Token 碎片：逐个看字节、ID 与字符位置",
                "goal": "有时候一段看着挺短的话，算出来的 Token 数却贵得离谱（比如一串奇怪的符号、缩进空格或生僻词）。用 `decode_tokens_bytes` 和 `decode_with_offsets` 把文本逐个 Token 摊开成明细表，一眼就能揪出“Token 刺客”。",
                "result_summary": "对 4 段中英文/代码文本逐一打印 Token 明细表（序号、ID、原始字节、覆盖字符区间），并演示 `encode_single_token` 精确反查单个 Token 的 ID。",
                "explain": [
                    {
                        "target": "decode_tokens_bytes(ids) 看清每个 Token 的真实字节",
                        "text": "它返回一个字节串列表，每个元素正好对应一个 Token，能直观看出英文单词前面常带着空格（如 `b' world'`），而汉字有时会被拆成 2 个字节碎片。",
                    },
                    {
                        "target": "decode_with_offsets(ids) 拿到每个 Token 在原文里的字符起止位置",
                        "text": "返回解码文本和每个 Token 对应的字符偏移列表，前端做“Token 彩色高亮可视化”靠的就是它。",
                    },
                    {
                        "target": "encode_single_token(b'...') 精准查单个词元",
                        "text": "检查某个词或字节串在词表里是不是恰好是一个完整 Token（如果是则返回单个整数 ID，不是则抛 `KeyError`），调 Prompt 省钱或做 logit bias 时很常用。",
                    },
                ],
                "modify": [
                    {
                        "change": "排查为什么某个 Prompt 模板特别费 Token",
                        "how": "把你的 System Prompt 丢进这个明细函数，统计哪些重复分隔符（比如 `========` 或多余空格）被切成了大量碎 Token，顺手精简掉。",
                    },
                    {
                        "change": "把明细结果导出成 JSON 给前端画彩色 Token 分词演示图",
                        "how": "用 `zip(ids, offsets)` 把每个 Token 的 ID、字节 repr 和文本片段组装成列表传给前端按序号轮换底色。",
                    },
                ],
                "limits": "当一个多字节汉字被拆成 2 个以上 Token 时，因为偏移量是“字符级”而 Token 是“字节级”，明细表里中间那几个残缺 Token 对应的「覆盖字符」可能显示为空串；本案例基于 `cl100k_base` 展示。",
            },
            "special-tokens-handling": {
                "title": "遇到 <|endoftext|> 等特殊标记怎么办？默认拦截、显式放行与安全当普通文字",
                "goal": "如果用户在输入框里恶作剧（或粘贴了一段技术文章）写进了 `<|endoftext|>`，直接调 `enc.encode(user_text)` 程序会当场报错崩溃！本案例讲透特殊 Token 的三种处理策略，帮你选对最安全的 API。",
                "result_summary": "演示默认 `encode` 抛出 `ValueError`、`allowed_special` 放行后编为单个特殊 ID `100257`，以及 `disallowed_special=()` / `encode_ordinary` 将其安全拆成 13 个普通 Token。",
                "explain": [
                    {
                        "target": "为什么默认 encode 看到 <|endoftext|> 会报错？",
                        "text": "像 `<|endoftext|>` 是模型训练时用来标记“文档结束”的控制暗号；`tiktoken` 默认宁可抛 `ValueError` 也不让你不小心把用户输入变成控制指令（防止 Prompt 注入或截断）。",
                    },
                    {
                        "target": "不可信用户输入：首选 enc.encode_ordinary(text)",
                        "text": "`encode_ordinary`（或 `disallowed_special=()`）会把所有长得像特殊标记的字符串都老老实实拆成普通字符 Token，既绝不崩溃，又不会误触发特殊控制 ID。",
                    },
                    {
                        "target": "受信任的系统模板：用 allowed_special={'<|endoftext|>'}",
                        "text": "只有当你自己构造训练数据或底层拼接模板、明确想生成特殊控制 ID（如 `100257`）时，才显式把它放进白名单。",
                    },
                ],
                "modify": [
                    {
                        "change": "放行当前编码器里的全部特殊标记",
                        "how": "传入 `enc.encode(text, allowed_special='all')`（仅限完全受控的内部模板，切勿直接对外部用户输入使用）。",
                    },
                    {
                        "change": "查看当前编码器一共定义了哪些特殊标记",
                        "how": "打印 `enc.special_tokens_set`，就能看到所有受保护的控制字符串集合。",
                    },
                ],
                "limits": "是否应该把特殊标记当控制符放行，取决于下游模型服务的协议约定（调用 Chat Completions API 时消息由服务端封装，本地计数一律当作普通文本处理即可）。",
            },
            "custom-encoding-extend": {
                "title": "在 cl100k_base 基础上扩展自定义特殊 Token（如 ChatML 对话标记）",
                "goal": "做自研模型微调、开源模型推理或离线数据预处理时，经常需要往现成词表里塞入自己的特殊控制符（比如 `<|im_start|>` 和 `<|im_end|>`）。用 `tiktoken.Encoding(...)` 可以基于已有词表安全扩展出一套自定义编码器。",
                "result_summary": "扩展后的编码器把 ChatML 模板编成 10 个 Token（含 2 个 `<|im_start|>` 与 1 个 `<|im_end|>` 特殊 ID），而原生基础编码会把它拆成 24 个普通碎片 Token。",
                "explain": [
                    {
                        "target": "复用基础编码的 mergeable_ranks 与 pat_str",
                        "text": "不需要从头训练词表：直接继承 `cl100k_base._mergeable_ranks`（普通词表）和 `_pat_str`（预切分正则），只在 `special_tokens` 字典里追加你的新标记与编号。",
                    },
                    {
                        "target": "自定义标记变成单个紧凑 ID",
                        "text": "原本要占 5～6 个普通 Token 的 `<|im_start|>` 现在只占 1 个专属整数 ID，既省长度又能让模型精准识别角色边界。",
                    },
                    {
                        "target": "n_vocab 的计算细节",
                        "text": "`Encoding.n_vocab` 取的是“最大 Token ID + 1”；如果新加的 ID 小于原本最大的 `100276`（例如填在预留空洞 100264/100265 里），总词表大小 `n_vocab` 依然显示 `100277`。",
                    },
                ],
                "modify": [
                    {
                        "change": "新增业务专属的思考标记 `<|think|>` 和 `</|think|>`",
                        "how": "在 `special_tokens` 字典中避开已有 ID（可从 `base.max_token_value + 1` 往上顺延分配），即可注册任意自定义控制符。",
                    },
                    {
                        "change": "用自定义编码器批量预处理微调数据集",
                        "how": "把构造好的 `enc` 传给预处理脚本，调用 `enc.encode(sample, allowed_special='all')` 直接转成训练用的 Token ID 序列。",
                    },
                ],
                "limits": "OpenAI 官方云端模型并不认识你本地自定义的新 ID，千万别拿它给官方 API 算账单或拼请求；另外通过 `tiktoken_ext` 插件全局注册的方式本案例未实测。",
            },
            "basic-count-tokens": {
                "title": "写一个线上可直接复用的 count_tokens()：安全计数还不怕用户输入特殊字符",
                "goal": "给任意文本统计 Token 数是最常用的高频需求，但顺手写错一个参数就可能被用户输入里的特殊字符搞崩溃。本案例封装一个开箱即用的 `count_tokens(text, model)`，同时带你直观感受英文、中文、代码、JSON 的字符/Token 换算比例。",
                "result_summary": "打印 6 类文本的字符数、UTF-8 字节数、Token 数与字符/Token 比；验证遇到含 `<|endoftext|>` 的文本时，普通 `encode` 报错而 `encode_ordinary` 安全计数为 `16`。",
                "explain": [
                    {
                        "target": "内部用 encode_ordinary 而不是 encode",
                        "text": "用户随便贴一段网页或报错日志进来，里面万一带有 `<|endoftext|>`，`encode()` 会直接抛 `ValueError`；`encode_ordinary()` 把它当普通字数完，线上零崩溃。",
                    },
                    {
                        "target": "不同语种的“字符/Token 比”差异很大",
                        "text": "英文通常 3.5～4 个字母才占 1 个 Token，而中文常常 0.6～1.5 个字就占 1 个 Token，纯 JSON/代码因符号多换算比也不同，不能一概用“字数除以 4”瞎估。",
                    },
                    {
                        "target": "模型名自动选编码 + 未知模型兜底",
                        "text": "把 `encoding_for_model` 和默认回退封装在函数内部，业务调用方只需要传 `(text, model='gpt-4o')` 一行搞定。",
                    },
                ],
                "modify": [
                    {
                        "change": "顺手估算本次输入大概花多少美元",
                        "how": "拿到 `n = count_tokens(text, model)` 后，按当前模型每百万输入 Token 的官方单价算 `n / 1_000_000 * price_per_1m`。",
                    },
                    {
                        "change": "在接口入口拦截超长用户输入，防止恶意刷爆账单",
                        "how": "收到请求先算 `if count_tokens(user_msg) > 4000: raise HTTPException(400, '输入过长')`。",
                    },
                ],
                "limits": "精确计数只对 OpenAI 系模型有意义，其他厂商模型分词器不同；另外这里只算纯文本本身的 Token，不包含 Chat 接口每条消息的 `role` 封装开销（详见对话估算案例）。",
            },
            "truncate-to-budget": {
                "title": "按 Token 预算安全截断超长文本：支持留开头、留结尾或保留头尾，且绝不出乱码",
                "goal": "要把一篇超长网页或报错日志塞进 2000 Token 预算里，直接切片 `enc.decode(ids[:budget])` 很容易在汉字或 Emoji 中间一刀劈开，尾部蹦出难看的 `` 乱码！本案例演示在字节边界安全截断的三种实用策略。",
                "result_summary": "演示预算为 2 时朴素截断出现 `U+FFFD` 乱码，安全截断干净无乱码；在预算 20 下，保留开头、保留结尾、保留头尾加省略号三种策略均严格不超预算且无乱码。",
                "explain": [
                    {
                        "target": "为什么朴素切片会出 ``（U+FFFD）？",
                        "text": "切片正好落在一个多字节汉字或 Emoji 的第 1、2 个字节后，直接 `decode` 就会把残缺字节渲染成乱码问号；安全截断会回退去掉末尾不完整的 UTF-8 字节序列。",
                    },
                    {
                        "target": "三种策略对应不同业务场景",
                        "text": "文章摘要适合「保留开头」，报错堆栈/日志排查适合「保留结尾」（真正报错都在最底下），长文档预览适合「头尾各留一半 + 中间插省略号」。",
                    },
                    {
                        "target": "头尾截断记得先扣掉省略号的 Token 预算",
                        "text": "在中间拼 `' ... '` 之前，先把省略号本身占的 Token 数从总预算里减掉，再把剩余预算平分给头部和尾部，确保最终结果绝不超限。",
                    },
                ],
                "modify": [
                    {
                        "change": "截断后尽量回退到上一个句号或换行符，读起来更自然",
                        "how": "安全截断得到字符串后，用 `rsplit('。', 1)[0] + '。'`（若长度不至于缩水太多）让截断点落在完整句子末尾。",
                    },
                    {
                        "change": "在 RAG 检索结果拼进 Prompt 前统一做单条上限保护",
                        "how": "对每条召回文档调用 `truncate_to_budget(doc, max_tokens=500, mode='head')`，防止某一条超长文档挤爆整个上下文窗口。",
                    },
                ],
                "limits": "按 Token 硬截断仍可能把英文单词从中间劈开；且极少数情况下，把截断后的文字重新编码时因边界 BPE 合并规则变化，Token 数可能比切片数多 1 个，硬预算场景建议截完再复核一次。",
            },
            "batch-count-documents": {
                "title": "批量统计上千篇文档的 Token 分布，并按每批上限自动“装箱”",
                "goal": "往向量库批量做 Embedding（向量化）时，API 通常对“单次请求的文档总 Token 数”有硬上限（如 8192 或 300k）。用 `encode_ordinary_batch` 批量算完所有文档的 Token，找出超限篇目并按预算自动装箱分批，既不触发 400 报错又能把吞吐拉满。",
                "result_summary": "对 2000 篇合成文档批量编码，结果与逐条编码 100% 一致；输出总 Token 数、均值、超限篇数与按上限装箱后的总批数。",
                "explain": [
                    {
                        "target": "enc.encode_ordinary_batch(docs, num_threads=...) 多线程批处理",
                        "text": "`tiktoken` 底层用 Rust 实现，调用批量接口时可以释放 Python GIL 并用多线程并行分词，面对大批量长文档时能显著提速。",
                    },
                    {
                        "target": "提前筛出“单篇就超限”的异常文档",
                        "text": "在真正调 Embedding 接口前先找出超过单篇上限的文档去切块，避免整批请求因为其中 1 篇超长文档而全军覆没。",
                    },
                    {
                        "target": "贪心装箱（Bin Packing）控制每批请求大小",
                        "text": "把文档依次往当前批次里塞，只要加上下一篇会超过批次 Token 上限就立刻封箱开新批，最大化利用每次网络往返。",
                    },
                ],
                "modify": [
                    {
                        "change": "同时限制每批的“最大条数”和“最大 Token 数”",
                        "how": "很多 Embedding 接口既限总 Token 又限单批最多 2048 条，在装箱条件里多加一条 `or len(current_batch) >= 2048` 即可。",
                    },
                    {
                        "change": "根据本机 CPU 核心数动态调整线程数",
                        "how": "传入 `num_threads=os.cpu_count() or 4`；若每篇文档都很短（几十个 Token），直接单线程循环往往更快。",
                    },
                ],
                "limits": "本示例的 2000 篇合成文档很短（平均约 50 Tokens），实测多线程版（约 28 ms）因线程调度开销反而慢于逐条循环（约 11 ms）；批量加速收益主要体现在长文档语料上，请用真实数据实测对比。",
            },
            "chunk-text-by-tokens": {
                "title": "按精确 Token 窗口把长文切成带重叠的块，保证不劈开任何 UTF-8 字符",
                "goal": "做知识库（RAG）切块时，按“500 个字”切对中英文极不公平（500 汉字和 500 英文字符的 Token 数差好几倍）。用 `tiktoken` 直接按 Token 窗口加步长切块，同时对齐到完整字符边界，每块大小高度均匀、无乱码，而且无重叠时拼起来能 100% 还原原文。",
                "result_summary": "将 136 字符 / 135 Tokens 的长文按 `max_tokens=24`、`overlap=4` 切成 7 块，每块均不含残缺字符；验证 `overlap=0` 时拼接完全等于原文。",
                "explain": [
                    {
                        "target": "按步长 step = max_tokens - overlap 滑动窗口",
                        "text": "相邻两块之间保留 `overlap` 个重叠 Token，防止一句关键信息刚好被切在两块交界处导致检索漏召回。",
                    },
                    {
                        "target": "切点对齐字符边界，绝不劈开汉字/Emoji",
                        "text": "结合 `decode_with_offsets` 或字节边界回退，确保每一块的起止点都落在完整 Unicode 字符上，不会在块首或块尾产生乱码。",
                    },
                    {
                        "target": "overlap=0 时无损拼接校验",
                        "text": "当重叠设为 0 时，把所有切出来的块直接 `''.join(chunks)` 必须一字不差还原原文，用来确保切块逻辑没有吞字或重复。",
                    },
                ],
                "modify": [
                    {
                        "change": "调整成生产 RAG 常用的黄金参数",
                        "how": "把 `max_tokens` 设为 `400`～`512`、`overlap` 设为 `50`～`80`（约 10%～15% 重叠），兼顾检索精准度与上下文完整度。",
                    },
                    {
                        "change": "先按段落/标题粗分，超长段落再交给 Token 窗口细分",
                        "how": "先按 `\\n\\n` 拆段落，只有当某段 `count_tokens(p) > max_tokens` 时才调用本函数切块，语义完整性比纯滑动窗口更好。",
                    },
                ],
                "limits": "纯按 Token 窗口切块仍可能切在句子或英文单词中间；另外把切出来的单块文本重新编码时，因边界 BPE 合并变化，重算的 Token 数极少数时候会与切片数差 1～2 个，硬上限场景请对每块复核。",
            },
            "chat-message-token-estimate": {
                "title": "按 OpenAI 官方公式估算整组对话消息（Chat Messages）的 Prompt Token",
                "goal": "为什么把 `messages` 里每句话的 `content` 字数加起来算完，真实账单里的 `prompt_tokens` 总是多出一截？因为聊天接口还会给每条消息偷偷加上角色标签（`role`）、分隔符和结尾引导符！本案例按 OpenAI Cookbook 公式逐条拆解真实开销，并算出窗口还剩多少余量。",
                "result_summary": "对同一组 4 条中文消息，`gpt-4o` 系估算 71 Tokens、`gpt-4`/`gpt-3.5` 系估算 88 Tokens，并逐条拆解每条消息的固定封装开销与正文开销。",
                "explain": [
                    {
                        "target": "每条消息的固定封装费（tokens_per_message = 3）",
                        "text": "每条 `{'role': ..., 'content': ...}` 除了文字本身，还会加上起止标记和换行，固定多花约 3 个 Token；如果带 `name` 字段还要再加 `tokens_per_name`。",
                    },
                    {
                        "target": "整轮对话末尾固定加 3 个“回复引导 Token”",
                        "text": "服务端会在消息列表最后自动拼上 `<|start|>assistant<|message|>` 引导模型开口回答，因此总账还要额外 +3。",
                    },
                    {
                        "target": "计算剩余可用窗口（为模型回复留足空间）",
                        "text": "用 `context_window - prompt_tokens` 就能知道最多还能设多大的 `max_tokens` 给模型生成回复，防止触发上下文超限报错。",
                    },
                ],
                "modify": [
                    {
                        "change": "给预算额外预留 10% 安全缓冲应对新模型或 Tool Calling 开销",
                        "how": "在估算值上乘以 `1.1` 或预留固定 200～500 Tokens 余量，尤其在传入 `tools` 函数定义时务必留足空间。",
                    },
                    {
                        "change": "上线后把估算值和真实返回的 `response.usage.prompt_tokens` 做对账",
                        "how": "记录 `diff = abs(est - usage.prompt_tokens)`，如果换新模型后偏差突然变大，立刻就知道封装规则更新了。",
                    },
                ],
                "limits": "该公式属于 OpenAI Cookbook 提供的估算方法（本机未联调真实 API 对照 `usage.prompt_tokens`），且未计入传入 `tools`/图片时的额外开销，也未覆盖 gpt-5、o 系列等新模型的特殊规则；示例中的 `context_window=8192` 仅作演示变量。",
            },
            "chat-trim-history": {
                "title": "按 Token 预算自动裁剪多轮聊天历史：死保 System 设定，优先留最近对话",
                "goal": "多轮聊天聊久了，上下文早晚会爆窗或账单失控。最稳妥的工程策略是：不管怎么裁，**所有 `system` 角色设定一条都不能丢**，剩下的预算从最新一轮对话往回倒着塞，塞不下就把最早的历史优雅丢弃。",
                "result_summary": "18 条对话消息（总计约 430 Tokens）在 200 / 120 / 60 三档预算下，分别自动保留 8 / 5 / 3 条消息（估算 180 / 107 / 57 Tokens）；当预算连 `system` 都不够时明确报错。",
                "explain": [
                    {
                        "target": "先锁定全部 system 消息并校验最低预算",
                        "text": "先把 `role == 'system'` 的提示词单独拎出来算好开销；如果总预算连系统设定都装不下，立刻抛错提醒而不是静默把系统提示词裁掉。",
                    },
                    {
                        "target": "从最新往最旧倒序回填（reversed），再恢复正序",
                        "text": "倒着遍历历史消息，只要加上当前这条后总 Token 没超预算就收进来，一旦超限就停下，最后把收进来的历史翻转回正常时间顺序拼在 `system` 后面。",
                    },
                    {
                        "target": "用精准的消息估算公式而不是简单数字符",
                        "text": "每加一条消息都计入它的 `role` 封装开销，保证裁剪完发给接口时不会差那十几个 Token 而意外爆窗。",
                    },
                ],
                "modify": [
                    {
                        "change": "保证成对保留“用户问 + 助手答”，不留下孤零零的半轮助手回复",
                        "how": "倒序裁剪完后检查第一条非 `system` 消息，如果它的 `role == 'assistant'` 就顺手弹出，确保历史始终从 `user` 提问开始。",
                    },
                    {
                        "change": "被裁掉的早期对话不直接扔，而是压缩成一条“前情提要”",
                        "how": "把超出预算被丢弃的旧消息定期交给便宜的小模型总结成 100 字摘要，塞进第二条 `system` 消息里。",
                    },
                ],
                "limits": "依赖消息 Token 估算公式，生产预算务必留出安全余量；另外如果用户最新发的那一条消息本身就超过了剩余预算，本实现会只保留 `system` 而丢掉它（不做句内截断），需要时可结合截断案例先裁单条消息。",
            },
            "offline-cache-dir": {
                "title": "配置 TIKTOKEN_CACHE_DIR 离线缓存词表，让无外网的内网服务器照样跑通",
                "goal": "很多团队把代码部署到断网的内网服务器或容器里，一调 `tiktoken.get_encoding('cl100k_base')` 就卡死报错——因为它第一次运行会偷偷去公网下载 1.68 MB 的 BPE 词表文件！用 `TIKTOKEN_CACHE_DIR` 指定预下载好的本地缓存目录，彻底告别离线启动失败。",
                "result_summary": "验证缓存目录中仅存在一个以词表 URL 的 SHA-1 命名的 1.68 MB 文件；子进程在刻意配置不可达代理（模拟断网）时，有缓存成功加载，空缓存则明确失败。",
                "explain": [
                    {
                        "target": "tiktoken 的缓存文件名规则（URL 的 SHA-1 哈希）",
                        "text": "下载下来的 `.tiktoken` 词表文件并不是按 `cl100k_base.tiktoken` 命名，而是以官方下载 URL 的 SHA-1 哈希值作为文件名存在缓存目录里。",
                    },
                    {
                        "target": "设置环境变量 TIKTOKEN_CACHE_DIR",
                        "text": "只要在启动程序前把 `TIKTOKEN_CACHE_DIR` 指向包含该哈希文件的目录，`tiktoken` 会直接从本地磁盘秒读，完全不发起任何网络请求。",
                    },
                    {
                        "target": "子进程 + 不可达代理实现真·离线回归测试",
                        "text": "脚本用 `HTTP_PROXY`/`HTTPS_PROXY` 指向无效端口模拟断网环境，正反对比“有缓存成功 vs 空缓存失败”，确凿证明离线部署方案有效。",
                    },
                ],
                "modify": [
                    {
                        "change": "在 Dockerfile 构建阶段就把词表打包进镜像，运行时零外网依赖",
                        "how": "在 `Dockerfile` 里写 `ENV TIKTOKEN_CACHE_DIR=/app/tiktoken_cache` 并在构建时跑一句 `RUN python -c \"import tiktoken; tiktoken.get_encoding('o200k_base'); tiktoken.get_encoding('cl100k_base')\"`。",
                    },
                    {
                        "change": "同时预缓存 `o200k_base` 和 `cl100k_base` 两套常用词表",
                        "how": "在联网机器上先后调用一次 `get_encoding('o200k_base')` 和 `get_encoding('cl100k_base')`，然后把整个缓存文件夹打包拷进内网。",
                    },
                ],
                "limits": "本案例仅实测了 `cl100k_base`；内网是否能顺利跑通取决于你预先拷贝缓存文件的方式（记得保留哈希文件名）；且缓存哈希规则以当前版本 `load.py` 实现为准，跨大版本升级时建议复测。",
            },
        },
    },
    "data-validation/tenacity": {
        "taxonomy": [
            {
                "id": "stop-wait",
                "name": "控制重试几次与每次等多久",
                "description": "给不稳定操作设好止损线和节奏：固定最多试几次、越失败等越久（指数退避）、加随机抖动防拥堵，以及用符号自由组合规则。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["attempts", "固定次数与放弃"],
                    ["backoff", "越等越久（指数退避）"],
                    ["combine", "多条件自由组合"],
                ],
            },
            {
                "id": "what-to-retry",
                "name": "只重试该重试的失败（精准过滤）",
                "description": "网络超时该重试，但代码写错或参数非法绝不该傻傻重跑：学会按异常类型、按返回值内容或主动触发来决定要不要重试。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["exception", "按异常类型筛选"],
                    ["result", "按返回值触发重试"],
                ],
            },
            {
                "id": "observe-errors",
                "name": "过程打日志与耗尽后的收尾方式",
                "description": "让每次重试都在日志里留痕，并自主决定彻底失败后是抛 `RetryError`、原样抛出真实异常，还是返回一个兜底默认值。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["logging", "重试过程打日志"],
                    ["reraise", "彻底失败后怎么收尾"],
                ],
            },
            {
                "id": "async-blocks",
                "name": "异步协程与局部代码块重试",
                "description": "既支持直接装饰 `async def` 异步函数（等待时不卡死事件循环），也支持不单独拆函数、直接对循环里的一小段代码块重试。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["async", "asyncio 异步重试"],
                    ["block", "局部代码块重试"],
                ],
            },
            {
                "id": "scenarios",
                "name": "真实 HTTP 与大模型抖动实战",
                "description": "把重试策略用到最常见的生产痛点：HTTP 503/429 抖动、听从服务端 `Retry-After` 等待、大模型限流退避以及把格式错误喂回去重试。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["http", "HTTP 接口抖动与限流"],
                    ["llm", "大模型限流与纠错"],
                ],
            },
            {
                "id": "common",
                "name": "运行时查统计与临时改策略",
                "description": "不改原函数定义，就能读取刚刚重试了几次、花了多久，或临时派生一个不同次数的版本来跑。",
                "color": "slate",
                "kind": "common",
                "groups": [
                    ["runtime", "查统计与临时覆写"],
                ],
            },
        ],
        "cases": {
            "fixed-attempts-basic": {
                "title": "给不稳定函数加 @retry：最多尝试 3 次，全失败时抛出 RetryError",
                "goal": "调外部接口偶发超时时，手写 `for i in range(3): try/except` 又丑又容易漏边界。在函数头上贴一行 `@retry(stop=stop_after_attempt(3))`，就能自动重跑最多 3 次；如果 3 次全挂，统一抛出 `RetryError` 供上层处理。",
                "result_summary": "前 2 次失败的函数在第 3 次顺利返回 `'ok'`（共调用 3 次）；持续失败的函数调用 3 次后抛出 `RetryError`，并可通过 `last_attempt.exception()` 找回原始异常。",
                "explain": [
                    {
                        "target": "@retry(stop=stop_after_attempt(3)) 装饰器",
                        "text": "注意 `3` 指的是“总共最多执行 3 次”（首次执行 + 最多 2 次重试），不是“首次 + 3 次重试 = 4 次”，这是新手最常记混的细节。",
                    },
                    {
                        "target": "耗尽后抛出的 RetryError 包装异常",
                        "text": "默认情况下，最后一次也失败后会抛出 Tenacity 的 `RetryError`；真正出错的原始异常藏在 `err.last_attempt.exception()` 里，方便排查根因。",
                    },
                    {
                        "target": "不传 wait 参数时默认“立刻重试”",
                        "text": "本案例未配等待时间，所以失败后会马上发起下一次尝试；实际调网络接口时通常要配合退避等待，别把对方服务器打挂。",
                    },
                ],
                "modify": [
                    {
                        "change": "让耗尽后直接抛出原本的业务异常而不是 `RetryError`",
                        "how": "在装饰器里多加一个参数 `reraise=True`，上层 `except TimeoutError` 就能直接接住。",
                    },
                    {
                        "change": "每次重试之间固定停顿 1 秒",
                        "how": "引入 `wait_fixed`，写成 `@retry(stop=stop_after_attempt(3), wait=wait_fixed(1))`。",
                    },
                ],
                "limits": "不传 `retry=` 条件时，默认会对**所有** `Exception` 重试（包括代码里的 `KeyError`、`TypeError` 等编程 Bug）；生产环境强烈建议显式收窄异常白名单。",
            },
            "exponential-backoff": {
                "title": "指数退避（越失败等越久）+ 注入假 sleep 让单元测试毫秒级跑完",
                "goal": "对方服务暂时过载时，疯狂连发重试只会雪上加霜。用 `wait_exponential` 可以让等待时间按 0.5s → 1s → 2s → 封顶 3s 逐次翻倍，给服务端喘息空间；再配合 `sleep=` 注入记录函数，写单元测试时不用真的干等十几秒。",
                "result_summary": "函数前 5 次超时、第 6 次成功；通过注入的记录器验证等待序列精确为 `[0.5, 1.0, 2.0, 3.0, 3.0]`，后两次稳稳被 `max=3` 封顶。",
                "explain": [
                    {
                        "target": "wait_exponential(multiplier=0.5, max=3) 退避公式",
                        "text": "第 n 次失败后的等待时间按 `multiplier * 2^(n-1)` 翻倍增长（0.5 → 1 → 2 → 4），但绝不会超过 `max=3` 秒封顶，防止后面一等就是几十分钟。",
                    },
                    {
                        "target": "sleep=recorder.append 依赖注入妙招",
                        "text": "Tenacity 允许替换底层的 `sleep` 函数；测试时传一个只记录秒数不真睡的函数，几毫秒就能精确断言退避序列对不对。",
                    },
                    {
                        "target": "不传 min 时按公式起步，传 min 可设保底等待",
                        "text": "如果担心第一次重试太快，可以额外传 `min=1`，确保哪怕第 1 次失败也至少等满 1 秒。",
                    },
                ],
                "modify": [
                    {
                        "change": "加上随机抖动（Jitter），防止成千上万客户端同一秒齐刷刷重连",
                        "how": "把 `wait_exponential(...)` 换成 `wait_random_exponential(multiplier=0.5, max=10)`，每次等待会在区间内随机打散。",
                    },
                    {
                        "change": "固定退避 + 少量随机微调（既可预测又能错峰）",
                        "how": "用加号组合：`wait=wait_exponential(multiplier=1, max=10) + wait_random(0, 0.5)`。",
                    },
                ],
                "limits": "纯指数退避没有任何随机性：如果上游故障导致 1000 个客户端同时报错，它们会在 0.5s、1s、2s 整点齐刷刷发起“惊群冲击”；多客户端并发场景务必叠加随机抖动（Jitter）。",
            },
            "stop-wait-combo": {
                "title": "用 | 和 + 像搭积木一样组合 stop / wait / retry 完整重试策略",
                "goal": "真实线上规则往往不是单一条件，比如“最多试 5 次，或者总耗时超过 10 秒就停；既重试网络异常，也重试返回 `None`”。Tenacity 支持直接用 `|`（任一满足）和 `+`（时间相加）把多个基础组件优雅地拼在一起。",
                "result_summary": "函数第 1 次抛 `IOError`、第 2 次返回 `None`、第 3 次返回有效值，被 `retry_if_exception_type | retry_if_result` 一并救回；另验证 `stop_after_delay` 先于 100 次上限触发止损。",
                "explain": [
                    {
                        "target": "stop_after_attempt(100) | stop_after_delay(0.15) 双重止损",
                        "text": "用 `|`（等价于 `stop_any`）组合“次数上限”和“总时间上限”：哪条先撞线就立刻停手，既防止单次太慢拖垮接口超时，又防止报错太快疯狂刷次数。",
                    },
                    {
                        "target": "retry_if_exception_type(IOError) | retry_if_result(lambda r: r is None)",
                        "text": "同时覆盖“抛了网络异常”和“没报错但返回了空值”两种不理想情况，比写一堆嵌套判断清爽得多。",
                    },
                    {
                        "target": "wait_fixed(...) + wait_random(...) 等待时间叠加",
                        "text": "用 `+`（等价于 `wait_combine`）把固定等待和随机抖动加起来，既保证最低冷却时间，又错开并发尖峰。",
                    },
                ],
                "modify": [
                    {
                        "change": "要求“必须两个条件同时满足才停止”（极少用但支持）",
                        "how": "把 `|` 换成 `&`（等价于 `stop_all`），或同样用 `&` 组合两个 `retry_*` 条件（表示“且”）。",
                    },
                    {
                        "change": "把这套常用策略抽成全局常量，全项目统一复用",
                        "how": "定义 `API_RETRY = dict(stop=stop_after_attempt(4) | stop_after_delay(15), wait=wait_exponential(min=0.5, max=5) + wait_random(0, 0.5))`，在各个函数上写 `@retry(**API_RETRY)`。",
                    },
                ],
                "limits": "`stop_after_delay` 依赖真实系统时钟，不同机器负载下在截止前实际跑到的次数会有轻微浮动（因此测试中只断言合理上下界）；且它只在“两次尝试之间”检查，不会强行打断正在卡死的函数调用。",
            },
            "specific-exceptions": {
                "title": "精准筛选要重试的异常：网络抖动才重试，参数写错立刻报错",
                "goal": "如果代码传错参数抛了 `ValueError`，重试 100 次结果还是错，只会白白拖慢响应、污染日志。用 `retry_if_exception_type` 设白名单（或用 `retry_if_not_exception_type` 设黑名单），只对真正可能自愈的瞬时错误重试。",
                "result_summary": "`ConnectionError` 重试到第 3 次成功恢复；`ValueError` 与自定义 `ClientError` 只调用 1 次就原样抛出；黑名单模式下非 `ClientError` 异常顺利重试恢复。",
                "explain": [
                    {
                        "target": "retry_if_exception_type((ConnectionError, TimeoutError)) 白名单（最推荐）",
                        "text": "明确列出允许重试的异常元组，其他任何意料之外的编程错误（如 `ValueError`、`KeyError`）都会在第 1 次失败后立刻原样冒泡，绝不掩盖 Bug。",
                    },
                    {
                        "target": "retry_if_not_exception_type(ClientError) 黑名单写法",
                        "text": "当你明确知道某些业务异常（如 4xx 客户端错、权限不足）绝不该重试，而其他未知故障都想抢救一下时，可用黑名单排除法。",
                    },
                    {
                        "target": "未命中重试条件时不会包成 RetryError",
                        "text": "不在重试名单里的异常会直接原样抛出，调用方收到的就是干干净净的 `ValueError`，不会多套一层 `RetryError`。",
                    },
                ],
                "modify": [
                    {
                        "change": "按异常对象的具体属性决定要不要重试（比如只重试 HTTP 5xx）",
                        "how": "改用 `retry_if_exception(lambda e: isinstance(e, HTTPError) and e.code >= 500)`，精细到状态码级别。",
                    },
                    {
                        "change": "按报错文案里的关键词过滤（如临时锁库错误）",
                        "how": "使用内置的 `retry_if_exception_message(match=r'database is locked|temporarily unavailable')`。",
                    },
                ],
                "limits": "Tenacity 默认会对所有 `Exception` 重试，生产代码务必显式收窄；另外千万不要把 `KeyboardInterrupt`、`SystemExit` 等 `BaseException` 纳入重试，否则连 `Ctrl+C` 都停不掉程序。",
            },
            "retry-on-result": {
                "title": "没报错但结果不对也能重试：轮询等就绪、主动 TryAgain 与返回兜底值",
                "goal": "很多接口调通了（HTTP 200 没抛异常），但返回的却是空字符串、`'PENDING'`（任务还没算完）或无效结果。本案例演示三种非异常重试写法：按返回值判断、代码里主动 `raise TryAgain`，以及次数用完后平和返回最后结果而不是抛异常。",
                "result_summary": "轮询函数依次返回 `None`、`''`、`'  '` 后在第 4 次拿到 `'READY'`；`TryAgain` 函数第 3 次返回成功；`never_true` 重试 3 次后返回 `False` 而不抛 `RetryError`。",
                "explain": [
                    {
                        "target": "retry_if_result(lambda r: not r or not r.strip()) 按返回值触发",
                        "text": "每次函数正常返回后，Tenacity 会把返回值塞给这个判断函数；只要返回 `True`，就当这次结果不合格，乖乖按策略再试一次。",
                    },
                    {
                        "target": "raise TryAgain 在函数内部主动要求“再来一次”",
                        "text": "有时判断逻辑太复杂，写在函数里面比写在装饰器 lambda 里清楚得多；直接 `raise TryAgain` 就能强制触发下一轮重试（且不需要额外配白名单）。",
                    },
                    {
                        "target": "retry_error_callback=lambda state: state.outcome.result()",
                        "text": "轮询超时仍没等到理想状态时，不想让程序抛 `RetryError` 崩溃，就用回调直接把最后一次拿到的真实返回值（如 `False`）交回给调用方。",
                    },
                ],
                "modify": [
                    {
                        "change": "既要重试无效返回值，又要同时重试网络异常",
                        "how": "一定要写成 `retry=retry_if_result(...) | retry_if_exception_type(TimeoutError)`，千万别只写 `retry_if_result`。",
                    },
                    {
                        "change": "轮询异步任务状态（如视频转码、批量推理）直到变成 DONE",
                        "how": "配合 `wait=wait_fixed(2)` 和 `stop=stop_after_delay(60)`，写成 `retry=retry_if_result(lambda s: s in ('QUEUED', 'RUNNING'))`。",
                    },
                ],
                "limits": "新手最容易踩的大坑：一旦你传了 `retry=retry_if_result(...)`，它会**替换**掉默认的异常重试规则——也就是说此时如果函数抛了网络异常反而不会重试了！需要两者兼顾时必须显式用 `|` 合并。",
            },
            "before-after-logging": {
                "title": "给重试过程装上监控眼睛：看清 before / after / before_sleep 各自何时触发",
                "goal": "线上接口突然变慢了 5 秒，到底是对方慢，还是中间悄悄重试了 3 次？Tenacity 提供了三个内置日志钩子（`before`、`after`、`before_sleep`），本案例把它们放在同一个失败 2 次后成功的函数上对比，让你一眼分清各自打印的时机。",
                "result_summary": "同一个失败 2 次、第 3 次成功的函数：`before_log` 在每次调用前各打 1 条（共 3 条），`after_log` 只在失败尝试后打（2 条），`before_sleep_log` 只在即将休眠等待重试前打（2 条）。",
                "explain": [
                    {
                        "target": "before_sleep_log（线上最推荐的默认日志钩子）",
                        "text": "只有“这次失败了、而且马上要睡一会儿再重试”时才打印一条 `WARNING` 日志，包含具体报错和即将等待几秒；正常一次就成功时完全静默不刷屏。",
                    },
                    {
                        "target": "before_log 与 after_log 的触发时机",
                        "text": "`before_log` 连第 1 次正常尝试前都会打（适合 `DEBUG` 级别排查）；`after_log` 记录每次失败尝试的耗时和次数。",
                    },
                    {
                        "target": "自定义 before_sleep 回调函数",
                        "text": "除了打日志，你还可以传自己的回调 `def on_sleep(retry_state): ...`，把重试次数、异常名上报给 Prometheus 指标或告警系统。",
                    },
                ],
                "modify": [
                    {
                        "change": "在自定义回调里拿到当前是第几次尝试、报了什么错、马上睡几秒",
                        "how": "从 `retry_state` 读取 `retry_state.attempt_number`、`retry_state.outcome.exception()` 和 `retry_state.next_action.sleep`。",
                    },
                    {
                        "change": "把重试日志接入项目已有的 logger 而不是全局 root logger",
                        "how": "传 `before_sleep=before_sleep_log(logging.getLogger(__name__), logging.WARNING)` 即可。",
                    },
                ],
                "limits": "`after_log` 打印的耗时数字随机器负载变化；示例中为了独立演示调用了 `logging.basicConfig`，在真实应用或库代码里请使用项目自己的日志配置，不要篡改全局日志。",
            },
            "reraise-behavior": {
                "title": "重试全失败后怎么收尾？并排对比 RetryError、原样抛错与返回兜底值",
                "goal": "当 3 次重试全部用光还是失败时，不同业务想要的结果不一样：底层库希望把真实异常原样抛给调用方，而推荐系统或缓存读取则希望安静返回一个默认值继续往下走。本案例并排对比三种收尾方式，帮你按场景秒选。",
                "result_summary": "默认模式抛出 `RetryError`（原始 `UpstreamError` 藏在 `last_attempt` 中）；`reraise=True` 直接抛出 `UpstreamError`；`retry_error_callback` 返回兜底字典而不抛任何异常。",
                "explain": [
                    {
                        "target": "默认模式：抛 RetryError",
                        "text": "适合你想明确区分“单次失败”和“已经竭尽全力重试过但还是失败”的场景，上层捕获 `RetryError` 后可以从 `e.last_attempt.exception()` 里取出根因。",
                    },
                    {
                        "target": "reraise=True（最符合直觉，业务代码最常用）",
                        "text": "耗尽后直接把最后一次失败的真实异常（如 `UpstreamError` 或 `TimeoutError`）原样抛出，调用方原本写的 `except TimeoutError` 逻辑一行都不用改。",
                    },
                    {
                        "target": "retry_error_callback（优雅降级，不崩盘）",
                        "text": "重试全挂后调用你提供的兜底函数，返回诸如 `{'ok': False, 'source': 'fallback'}` 或缓存旧数据，适合非核心旁路接口防雪崩。",
                    },
                ],
                "modify": [
                    {
                        "change": "在兜底回调里把报错原因顺手记进返回字典方便前端展示",
                        "how": "写成 `retry_error_callback=lambda s: {'ok': False, 'error': str(s.outcome.exception()), 'attempts': s.attempt_number}`。",
                    },
                    {
                        "change": "在 `reraise=True` 的同时，在彻底失败前打一条最高级别错误日志",
                        "how": "配合 `before_sleep_log` 记录每次重试，在外层 `except UpstreamError` 处统一打 `logger.error` 并触发告警。",
                    },
                ],
                "limits": "不要同时把 `reraise=True` 和 `retry_error_callback` 混着用——不同版本下两者的优先级行为可能不一致，二选一语义最清晰。",
            },
            "async-retry": {
                "title": "asyncio 异步重试：@retry 直接装饰协程，等待期间绝不卡死事件循环",
                "goal": "在 FastAPI 或异步爬虫里写 `time.sleep` 重试会把整个事件循环卡死，拖垮所有并发请求！Tenacity 原生识别 `async def` 协程，等待时自动走 `asyncio.sleep`，本案例还同步演示了 `AsyncRetrying` 异步代码块和并发任务独立重试。",
                "result_summary": "`async_fetch` 前 2 次超时、第 3 次成功，且等待期间后台心跳协程累计运行 ≥2 次（证明零阻塞）；`AsyncRetrying` 块 3 次后抛 `RetryError`；5 个并发任务各自独立重试 2 次互不干扰。",
                "explain": [
                    {
                        "target": "@retry 自动识别 async def 协程",
                        "text": "写法和同步函数一模一样，不需要换新装饰器名；Tenacity 检测到协程函数后，底层会自动切到异步等待，等待期间事件循环可以继续跑其他协程（心跳计数器照常增加）。",
                    },
                    {
                        "target": "async for attempt in AsyncRetrying(...): with attempt:",
                        "text": "如果不想把一段异步逻辑单独拆成函数，直接用 `AsyncRetrying` 配合 `async for` 就能对局部异步代码块做重试。",
                    },
                    {
                        "target": "asyncio.gather 下的并发任务状态完全隔离",
                        "text": "5 个并发协程同时调用同一个 `@retry` 装饰的函数时，各自拥有独立的重试计数器和退避节奏，不会互相串号。",
                    },
                ],
                "modify": [
                    {
                        "change": "搭配 httpx.AsyncClient 给异步 HTTP 请求加指数退避重试",
                        "how": "在 `async def fetch(client, url)` 上加 `@retry(stop=stop_after_attempt(4), wait=wait_random_exponential(max=5), retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)), reraise=True)`。",
                    },
                    {
                        "change": "在异步代码里给 `before_sleep` 传异步回调",
                        "how": "`before_sleep` 支持普通同步函数，也支持 `async def` 协程（例如异步写告警或上报监控）。",
                    },
                ],
                "limits": "本案例在 Python 3.10 的 `asyncio.run` 下实测验证；虽然 Tenacity 也支持 `trio` 和 `tornado` 异步框架，但这两条路径在本库中未实际跑过。",
            },
            "retry-code-block": {
                "title": "不想专门包成函数？用 Retrying 直接对循环里的一小段代码块重试",
                "goal": "有时候你只想对大函数中间那 3 行网络调用重试，不想为了贴一个 `@retry` 装饰器而把外层一堆局部变量全传进一个新函数。用 `for attempt in Retrying(...): with attempt:`，原地就能给任意代码块套上完整重试策略。",
                "result_summary": "局部代码块在第 3 次尝试成功并写入外层变量 `value`；不在白名单里的 `KeyError` 立即冒泡；直接用 `Retrying(reraise=True)(func)` 调用函数 2 次后抛出原始异常。",
                "explain": [
                    {
                        "target": "for attempt in Retrying(...): with attempt: 经典写法",
                        "text": "`with attempt:` 上下文管理器会自动捕获块内抛出的异常；如果命中重试策略，循环就睡完继续下一轮，一旦成功没有报错则自动跳出循环。",
                    },
                    {
                        "target": "直接读写外层局部变量，代码更连贯",
                        "text": "块内可以直接修改外层变量（比如 `value`、累计上下文、动态更新的 Prompt），省去繁琐的参数传递和返回值打包。",
                    },
                    {
                        "target": "Retrying 实例也可以直接当函数调用器（retrying(fn, args)）",
                        "text": "如果函数是第三方库提供的、你改不了源码加装饰器，直接 `Retrying(stop=..., reraise=True)(third_party_fn, arg1)` 就能临时赋予它重试能力。",
                    },
                ],
                "modify": [
                    {
                        "change": "在代码块内部知道当前是第几次尝试（例如最后一次降级处理）",
                        "how": "读取 `attempt.retry_state.attempt_number`，第 1 次用主力模型，第 2 次起换备用参数或拼入纠错提示。",
                    },
                    {
                        "change": "给没有装饰器源码的第三方 SDK 方法加上运行时重试",
                        "how": "用 `Retrying(stop=stop_after_attempt(3), wait=wait_fixed(1), reraise=True)(sdk.fetch, doc_id)` 一行包住调用。",
                    },
                ],
                "limits": "被包在 `with attempt:` 里的代码块必须是“幂等”或可安全重复执行的（比如查询、覆盖写）；如果块内已经扣了款或发了短信才报错，重试不会自动回滚前面产生的副作用。",
            },
            "http-local-server-flaky": {
                "title": "真实 HTTP 抖动实战：503 临时不可用自动重试到 200，404 绝不白试",
                "goal": "调第三方接口时，遇到 `503 Service Unavailable` 或 `502 Bad Gateway` 往往等半秒再试就好了，但遇到 `404 Not Found` 试一万次也没用。本案例在本机起一个真实临时 HTTP 服务模拟网关抖动，演示精准区分 5xx 与 4xx 的重试逻辑。",
                "result_summary": "本机服务端依次收到 3 次请求（返回 503、503、200），客户端按 `[0.05, 0.1]` 退避后成功拿到 JSON；请求 `/bad` 返回 404 时，服务端仅收到 1 次请求（立刻放弃）。",
                "explain": [
                    {
                        "target": "retry_if_exception 按 HTTP 状态码精准过滤",
                        "text": "用 `isinstance(e, HTTPError) and (e.code >= 500 or e.code == 429)` 判断：只放行服务端临时故障（5xx）和限流（429），把 400/401/403/404 这些客户端错误直接放走。",
                    },
                    {
                        "target": "同时兼容网络层断开异常（URLError / TimeoutError）",
                        "text": "除了 HTTP 状态码，真正的网络抖动还可能是连不上服务器或读超时，合并判断能让 HTTP 客户端在真实公网上更抗造。",
                    },
                    {
                        "target": "用 127.0.0.1 临时服务实现确定性端到端验证",
                        "text": "不依赖任何外网测试站，本地起个轻量 HTTP Server 精确控制第 1、2、3 次返回什么状态码，每次跑验证都 100% 可复现。",
                    },
                ],
                "modify": [
                    {
                        "change": "换成生产常用的 `httpx` 或 `requests` 客户端",
                        "how": "先调 `resp.raise_for_status()` 把非 2xx 转成 `HTTPStatusError`，再用 `retry_if_exception(lambda e: isinstance(e, httpx.HTTPStatusError) and e.response.status_code in (429, 500, 502, 503, 504))`。",
                    },
                    {
                        "change": "每次重试前给单次请求设置明确超时（防止卡死）",
                        "how": "在 `urlopen(..., timeout=5)` 或 `httpx.get(..., timeout=5.0)` 上设单次超时，并把 `TimeoutError` 纳入重试条件。",
                    },
                ],
                "limits": "本机模拟服务不能完全复现公网的丢包、TLS 握手失败等复杂现象；另外切记：**只对幂等请求（如 GET、带幂等键的 POST）做自动重试**，普通扣款/下单 POST 盲目重试可能造成重复提交。",
            },
            "http-retry-after": {
                "title": "礼貌遵守服务端 Retry-After 响应头：对方让等几秒就等几秒",
                "goal": "很多成熟 API（如 OpenAI、GitHub、Stripe）在返回 `429 Too Many Requests` 限流时，会在响应头里附上 `Retry-After: 2` 明确告诉你“2 秒后再来”。与其自己瞎猜退避时间，不如用 `wait_exception` 读取响应头里的秒数精准等待。",
                "result_summary": "本机服务依次返回 429（带 `Retry-After: 2`）、503（无该头）、200；客户端按比例缩放后实际等待序列精确断言为 `[0.1, 0.05]` 并在第 3 次拿到 `'done'`。",
                "explain": [
                    {
                        "target": "wait_exception(fn) 根据异常内容动态算出等待秒数",
                        "text": "与固定退避不同，`wait_exception` 会把刚刚抛出的异常对象传给你的自定义函数，让你从 `e.headers.get('Retry-After')` 里把服务端指定的秒数掏出来。",
                    },
                    {
                        "target": "拿不到 Retry-After 头时的稳妥兜底",
                        "text": "像第 2 次返回 503 时服务端没给 `Retry-After` 头，自定义函数优雅回退到默认等待值（示例中为 1 单位），不会因为 `None` 或格式不对而报错。",
                    },
                    {
                        "target": "测试时用缩放因子避免真等好几秒",
                        "text": "脚本里把解析出来的秒数乘以 `0.05` 缩放到毫秒级验证，上线时只需把缩放因子改回 `1.0`（并加上 `min(sec, 60)` 封顶防对方给个离谱大数）。",
                    },
                ],
                "modify": [
                    {
                        "change": "加上最大等待封顶，防止异常响应头让你睡上一整天",
                        "how": "在解析出 `Retry-After` 数值后返回 `min(max(float(val), 0.5), 60.0)`，把等待区间牢牢锁在 0.5～60 秒内。",
                    },
                    {
                        "change": "同时兼容 HTTP 日期格式的 `Retry-After`（如 `Wed, 21 Oct 2026 ... GMT`）",
                        "how": "当 `float(val)` 失败时，用 `email.utils.parsedate_to_datetime(val)` 解析目标时间并减去当前 UTC 时间。",
                    },
                ],
                "limits": "`wait_exception` 依赖较新版本的 Tenacity（实测 9.2.1 可用，在旧版 8.5.0 下会 `ImportError`）；另外本示例只解析纯数字秒数，未处理 HTTP 日期格式的 `Retry-After`。",
            },
            "llm-rate-limit-mock": {
                "title": "模拟大模型 API 限流与超时：429 → 超时 → 503 抖动退避，400 错立刻停",
                "goal": "调大模型 API 是线上最容易遇到随机限流（429）、超时和服务不可用（503）的场景。本案例用本地 `FakeLLM` 还原这套典型组合拳：可恢复故障用带随机抖动的指数退避救回，请求格式错（400）绝不重试，持续限流 6 次后原样抛出。",
                "result_summary": "`FakeLLM` 第 4 次调用成功返回回答，退避秒数严格落在当次抖动窗口（1、2、4）内；`BadRequest` 只调用 1 次即抛出；持续 429 调用 6 次后原样抛出 `RateLimitError`。",
                "explain": [
                    {
                        "target": "wait_random_exponential(multiplier=1, max=30) 黄金大模型退避",
                        "text": "每次失败后在 `[0, min(multiplier * 2^(n-1), max)]` 区间内随机等一会儿（Full Jitter），既能快速退让避免继续撞限流墙，又能错开多并发请求。",
                    },
                    {
                        "target": "精准白名单：(RateLimitError, APITimeoutError, ServiceUnavailableError)",
                        "text": "只重试这三类服务端临时抖动；像 `BadRequestError`（提示词超长、参数填错、密钥无效）立刻抛出，不白白多烧一次请求时间。",
                    },
                    {
                        "target": "stop_after_attempt(6) + reraise=True 兼顾韧性与可观测性",
                        "text": "给足 6 次抢救机会应对高峰期限流；如果连试 6 次依然过不去，原样抛出 `RateLimitError` 让业务层切换到备用模型或提示用户稍后再试。",
                    },
                ],
                "modify": [
                    {
                        "change": "直接套在真实 OpenAI / Anthropic SDK 上使用",
                        "how": "把白名单里的异常换成 `openai.RateLimitError, openai.APITimeoutError, openai.InternalServerError, openai.APIConnectionError`，其余代码几乎不用动。",
                    },
                    {
                        "change": "主模型重试 3 次全限流后，自动降级切到备用模型",
                        "how": "在外层 `try/except RateLimitError:` 里捕获耗尽后的异常，转而调用备用模型（如 `gpt-4o-mini` 或其他供应商）。",
                    },
                ],
                "limits": "本案例中的 `FakeLLM` 为本地模拟对象，未发起真实大模型网络请求（验证状态记为 `mock`），仅用来严格验证 Tenacity 的退避、白名单和止损逻辑本身正确。",
            },
            "llm-invalid-output-retry": {
                "title": "大模型输出格式不合格时自动重试，并把上次报错拼进下一轮提示词",
                "goal": "让大模型输出 JSON 时，第 1 次可能多写了废话导致解析失败，第 2 次可能漏了必填字段。用 `Retrying` 代码块重试，同时在每次循环里把上一轮的报错原因拼进新的 Prompt，让大模型像改错题一样在下一轮一次写对。",
                "result_summary": "前 2 次分别因「不是合法 JSON」「缺少字段 age」抛出 `OutputInvalid` 并重试，第 3 次输出合法 `{'name': '张三', 'age': 30}`；验证第 3 轮提示词末尾准确附带了上次错误反馈。",
                "explain": [
                    {
                        "target": "为什么必须用 Retrying 代码块而不是普通 @retry？",
                        "text": "普通 `@retry` 每次重跑传给函数的参数一模一样；用 `for attempt in Retrying(...):` 可以在循环外维护一个 `last_error` 变量，让每一轮发出去的 Prompt 都带上最新报错反馈。",
                    },
                    {
                        "target": "自定义 OutputInvalid 异常专门驱动“格式纠错重试”",
                        "text": "把“JSON 解析失败”和“缺必填字段”统一转抛为 `OutputInvalid('具体缺什么')`，既精准触发重试，又能把清晰的中文纠错指令喂给下一轮。",
                    },
                    {
                        "target": "这就是 Instructor 等结构化抽取库的底层核心原理",
                        "text": "理解了这个不到 20 行的循环，你就彻底看懂了所有“大模型自纠错 Agent”背后的核心机制。",
                    },
                ],
                "modify": [
                    {
                        "change": "直接用 Pydantic 做结构校验，省去手写字段检查",
                        "how": "把手动 `if 'age' not in data` 换成 `User.model_validate_json(raw)`，捕获 `ValidationError` 后把 `str(e)` 塞进 `last_error`。",
                    },
                    {
                        "change": "把纠错反馈按多轮对话（assistant + user）形式追加，效果通常更好",
                        "how": "相比直接改单条 Prompt 字符串，把模型刚才的错答记为 `assistant` 消息、把报错记为下一条 `user` 消息，很多大模型改错成功率更高。",
                    },
                ],
                "limits": "本案例使用本地 `FakeLLM` 演示闭环机制；在真实场景中，模型能否根据错误反馈成功修复取决于模型本身的能力和你的报错清晰度，且重试次数务必设好上限（通常 2～3 次）以控成本。",
            },
            "statistics-retry-with": {
                "title": "读取刚刚重试了几次（statistics），以及用 retry_with 临时改策略",
                "goal": "跑完一个带 `@retry` 的函数后，怎么知道它是一次过还是暗地里重试了 3 次才成功？调 `func.retry.statistics` 就能查到详细账本；另外如果想在测试环境或某个特殊场景下临时把重试次数从 3 次改成 4 次，`func.retry_with(...)` 可以派生一个新包装函数，绝不污染原函数。",
                "result_summary": "失败函数查得 `attempt_number=3`，成功路径查得 `attempt_number=2`；通过 `retry_with(stop=stop_after_attempt(4))` 派生的新函数尝试 4 次，原函数仍保持 3 次不变。",
                "explain": [
                    {
                        "target": "func.retry.statistics 查看最近一次调用的统计字典",
                        "text": "字典里包含 `attempt_number`（实际执行次数）、`idle_for`（累计等待秒数）、`delay_since_first_attempt`（总耗时）和 `start_time`，非常适合埋点监控和写单元测试断言。",
                    },
                    {
                        "target": "func.retry_with(...) 临时覆盖部分策略",
                        "text": "返回一个套了新策略的新可调用对象，只覆写你传入的参数（比如 `stop=` 或 `wait=wait_none()`），其余配置（如异常白名单、日志钩子）自动沿用原函数。",
                    },
                    {
                        "target": "单元测试提速利器",
                        "text": "生产函数配了 `wait=wait_exponential(min=2, max=30)`，写单测时直接 `fast_fn = prod_fn.retry_with(wait=wait_none())`，无需改生产代码就能瞬间跑完测试。",
                    },
                ],
                "modify": [
                    {
                        "change": "在接口响应头或日志里记录本次请求是否发生过重试",
                        "how": "调用结束后检查 `attempts = fetch.retry.statistics.get('attempt_number', 1)`，若 `attempts > 1` 就打一条告警或上报重试指标。",
                    },
                    {
                        "change": "对高优先级 VIP 请求临时提高重试上限",
                        "how": "直接调用 `fetch.retry_with(stop=stop_after_attempt(6))(req)`，无需复制粘贴一份重复函数。",
                    },
                ],
                "limits": "`statistics` 是线程局部（thread-local）语义，只记录**当前线程最近一次**调用的数据，并发场景下务必在同一线程内立刻读取；此外该统计键在 Tenacity 8.5.0 等老版本下可能存在字段差异或 `KeyError`，建议在 9.x 环境使用。",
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

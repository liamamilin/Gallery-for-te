#!/usr/bin/env python3
"""Wave 1D content upgrade: pathlib, json, asyncio, sqlite3, openpyxl (46 cases)."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/个人资料/2026/开发项目/一次性应用/Gallery_Taxonomy")

UPDATES = {
    "stdlib/pathlib": {
        "taxonomy": [
            {
                "id": "construct",
                "name": "路径拼接与拆分（告别手动拼斜杠）",
                "description": "用 `/` 号自动跨系统拼接文件夹路径、转成完整绝对路径，以及一键拆出文件名和后缀。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["join", "拼接与转绝对路径"],
                    ["parts", "拆文件名与改后缀"],
                ],
            },
            {
                "id": "dataset",
                "name": "按条件扫描与筛选文件",
                "description": "递归翻遍所有子文件夹收集指定后缀的数据文件，或只看当前一层目录里的配置文件。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["glob", "递归找全部同类文件"],
                    ["iter", "只看当前一层目录"],
                ],
            },
            {
                "id": "io",
                "name": "读写文本与建目录",
                "description": "两行代码安全读写带中文的文本文件、一次性建好多层嵌套输出目录，以及把长路径缩短成相对路径。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["rw", "直接读写文本文件"],
                    ["mkdir", "自动建多层目录"],
                    ["relative", "转成项目相对路径"],
                ],
            },
            {
                "id": "safety",
                "name": "路径安全与临时工作区",
                "description": "拦截恶意 `../` 越权访问项目外文件，并用自动销毁的临时文件夹存放中间产物。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["jail", "拦截越权路径（防逃逸）"],
                    ["temp", "用完自动删除的临时目录"],
                ],
            },
        ],
        "cases": {
            "glob-dataset-files": {
                "title": "递归扫描所有子文件夹，一次性收集全部 .txt 文本文件",
                "goal": "整理语料或批量处理文档时，文件往往散落在好几层子文件夹里，中间还夹着 `.md` 等无关文件。本案例用 `rglob('*.txt')` 一行代码翻遍所有子目录，只把 `.txt` 文件挑出来并按统一格式排好序。",
                "result_summary": "跳过 `ignore.md`，稳定收集并排序输出 `['a/1.txt', 'b/2.txt']`。",
                "explain": [
                    {"target": "base.rglob('*.txt')（递归通配符搜索）", "text": "`rglob` 是 recursive glob 的缩写，会自动钻进当前目录及下面所有层级的子目录，只匹配以 `.txt` 结尾的文件，省去自己手写 `os.walk` 循环。"},
                    {"target": "p.relative_to(base).as_posix()", "text": "把冗长的本机绝对路径裁成相对于 `base` 的短路径，并用 `.as_posix()` 强制统一成正斜杠 `/`——这样在 Windows 和 macOS 上打印出的路径完全一致。"},
                    {"target": "sorted(...) 固定顺序", "text": "不同操作系统返回目录文件的顺序不保证一致，套一层 `sorted()` 可以确保每次运行、每台电脑拿到的文件列表顺序完全相同。"},
                ],
                "modify": [
                    {"change": "同时收集 `.txt` 和 `.md` 多种后缀", "how": "把筛选改成 `[p for p in base.rglob('*') if p.is_file() and p.suffix in {'.txt', '.md'}]`。"},
                    {"change": "只想搜索文件名包含 `train` 的 JSONL 文件", "how": "把通配符改成 `base.rglob('*train*.jsonl')`。"},
                ],
                "limits": "如果目标文件夹下有几十万个文件（如 `node_modules` 或海量图片库），`rglob` 会一次性遍历全部子目录且不能中途跳过特定目录；超大目录建议改用 `os.scandir` 手动剪枝。",
            },
            "iterdir-filter-suffix": {
                "title": "只列出当前文件夹第一层的 .json 配置文件（不进子目录）",
                "goal": "当某个配置目录里混着 `.json` 配置、`.txt` 说明甚至子文件夹，而你只关心这一层里的 JSON 文件时，用 `iterdir()` 配合 `.suffix` 判断就能精准挑出它们，不会误抓子目录里的文件。",
                "result_summary": "忽略 `note.txt`，只列出当前层目录里的 `['a.json', 'b.json']`。",
                "explain": [
                    {"target": "cfg.iterdir()（单层遍历）", "text": "只枚举 `cfg` 目录直接包含的一级条目（文件和子目录），不会递归进入子目录，速度和可控性都比全盘搜索更好。"},
                    {"target": "p.suffix == '.json'（按扩展名过滤）", "text": "`.suffix` 会直接取出文件最后一个点号及其后的扩展名（带点号，例如 `.json`），比自己用字符串 `endswith` 切分更清晰。"},
                    {"target": "p.name（只取文件名）", "text": "从完整路径对象里只拿最后一段文件名（如 `a.json`），去掉前面的父目录路径，方便日志展示或当作字典键使用。"},
                ],
                "modify": [
                    {"change": "防止把名字碰巧带 `.json` 的文件夹也算进来", "how": "在条件里多加一句 `p.is_file()`，写成 `if p.is_file() and p.suffix == '.json'`。"},
                    {"change": "不区分大小写（同时匹配 `.JSON` 和 `.json`）", "how": "把条件改成 `p.suffix.lower() == '.json'`。"},
                ],
                "limits": "`iterdir()` 本身不保证返回顺序，且只遍历一层；如果需要按修改时间排序，需配合 `sorted(cfg.iterdir(), key=lambda p: p.stat().st_mtime)`。",
            },
            "mkdir-parents": {
                "title": "一次性建好多层嵌套文件夹，已存在也不报错",
                "goal": "写脚本保存每日运行结果（比如 `fixtures/runs/2026-12-14/trace`）时，如果中间某层文件夹还没建，普通建目录会直接报错；如果目录已经存在，再次运行也会报错。本案例演示 `mkdir(parents=True, exist_ok=True)` 这组标准防错写法。",
                "result_summary": "成功创建多层嵌套目录，重复执行第二次也不会报错，并打印出相对路径 `fixtures/runs/2026-12-14/trace`。",
                "explain": [
                    {"target": "parents=True（自动补齐所有缺失父目录）", "text": "相当于命令行里的 `mkdir -p`，不管路径中间缺了几层文件夹，都会一口气全部建好，不用一层层判断再创建。"},
                    {"target": "exist_ok=True（幂等容错）", "text": "“幂等”意思是同一段代码跑一遍和跑十遍效果一样。加上它之后，哪怕目录早就建好了，也不会抛出 `FileExistsError` 中断程序。"},
                    {"target": "out.is_dir() 断言确认", "text": "验证路径确实已经是一个存在的文件夹，防止同名普通文件占坑导致后续写入失败。"},
                ],
                "modify": [
                    {"change": "按当天日期自动生成输出目录", "how": "引入 `from datetime import date`，把固定日期换成 `date.today().isoformat()`。"},
                    {"change": "给单个文件路径提前建好它所在的父文件夹", "how": "对文件路径 `out_file` 调用 `out_file.parent.mkdir(parents=True, exist_ok=True)`，再写文件就不会报目录不存在。"},
                ],
                "limits": "如果目标路径上恰好已经存在一个同名的普通文件（不是文件夹），即使加了 `exist_ok=True` 依然会抛出 `FileExistsError`；多线程/多进程并发建目录时也务必保留 `exist_ok=True`。",
            },
            "parts-stem-suffix": {
                "title": "一键拆出路径里的各级目录、纯文件名和扩展名，并改后缀",
                "goal": "批量做文件格式转换（比如把 `data/train/shard-001.jsonl` 转成同名的 `.json` 文件）时，自己用 `split('/')` 和 `split('.')` 很容易踩坑。本案例展示 `Path` 自带的拆分与换后缀属性。",
                "result_summary": "准确拆出 `stem='shard-001'`、`suffix='.jsonl'`，并用 `with_suffix('.json')` 生成 `shard-001.json`。",
                "explain": [
                    {"target": "p.parts（按层级拆成元组）", "text": "把整条路径按文件夹层级拆开成 `('data', 'train', 'shard-001.jsonl')`，想取倒数第二级目录名直接用 `p.parent.name` 或 `p.parts[-2]` 即可。"},
                    {"target": "p.stem 与 p.suffix（纯文件名 vs 扩展名）", "text": "`p.name` 是带后缀的全名（`shard-001.jsonl`），`p.stem` 去掉了最后一个后缀（`shard-001`），`p.suffix` 则是扩展名（`.jsonl`）。"},
                    {"target": "p.with_suffix('.json')（无痛换后缀）", "text": "返回一个新路径对象，只替换最后一段扩展名，不会改动原文件本身，非常适合生成“同目录下转换后的输出文件名”。"},
                ],
                "modify": [
                    {"change": "给文件名加上 `_clean` 标记但保留原后缀", "how": "使用 `p.with_stem(p.stem + '_clean')`（Python 3.9+），得到 `shard-001_clean.jsonl`。"},
                    {"change": "处理 `.tar.gz` 这种双后缀文件", "how": "用 `p.suffixes` 查看所有后缀列表 `['.tar', '.gz']`，需要全部去掉时循环剥离或用字符串去除 `''.join(p.suffixes)`。"},
                ],
                "limits": "`with_suffix` 只会替换最后一个点号后的内容；如果文件名本身不含后缀但带版本号（如 `v1.2`），调 `with_suffix('.txt')` 会误把 `.2` 当成后缀替换掉。另外隐藏文件（如 `.env`）的 `stem` 行为在不同 Python 版本中有细微差异。",
            },
            "path-jail-under-root": {
                "title": "给文件访问加“路径牢笼”：拦截 ../ 越权读取敏感文件",
                "goal": "只要你的脚本或 Web 服务允许外部传入文件名（比如用户上传或模型工具调用传来的路径），攻击者就可能传入 `../secrets.txt` 试图跳出指定目录去读系统隐私文件。本案例用 `resolve()` 还原真实路径后检查归属，把越权路径牢牢挡在外面。",
                "result_summary": "正常路径 `docs/a.txt` 顺利放行，越权路径 `../secrets.txt` 被拦截并抛出 `ValueError`。",
                "explain": [
                    {"target": "先对 root 和 target 同时调用 .resolve()", "text": "`resolve()` 会把路径里的 `..`、`.` 和多余斜杠全部折叠计算成最终的真实绝对路径，让藏在字符串里的 `../` 无所遁形。"},
                    {"target": "root not in target.parents and target != root", "text": "直接检查真实目标路径的所有上级目录里是否包含 `root`（或刚好等于 `root`）。这比用字符串 `startswith` 安全得多，能避免 `/data_secret` 误匹配 `/data` 的经典漏洞。"},
                    {"target": "越权直接抛 ValueError", "text": "发现路径逃出根目录立刻中断并报错，绝不继续执行后面的读写操作。"},
                ],
                "modify": [
                    {"change": "Python 3.9+ 用更简洁的内置方法判断", "how": "可以把判断条件换成 `if not target.is_relative_to(root): raise ValueError(...)`，语义更直观。"},
                    {"change": "把 `safe_join` 封装成 FastAPI 或 Agent 工具的公共校验函数", "how": "在所有读写文件的工具入口统一调用 `safe_join(ALLOWED_DIR, user_input)`，确保不会漏网。"},
                ],
                "limits": "`resolve()` 会跟随软链接（symlink），如果目录内部被人放了一个指向外部敏感目录的软链接，`resolve()` 会把它解析成外部路径并被本逻辑拦截；但在极端并发下仍可能存在检查与打开文件之间的时间差（TOCTOU）。",
            },
            "path-join-resolve": {
                "title": "基于当前脚本位置拼接路径，再转成绝对路径（不怕切换运行目录）",
                "goal": "新手写相对路径（如 `'examples/a.py'`）时，换个目录运行脚本就会报“找不到文件”。本案例以当前脚本自带的 `__file__` 为锚点，用 `/` 拼出目标目录并转成绝对路径，无论在哪个文件夹启动命令都能准确找到。",
                "result_summary": "稳定定位到项目根目录下的 `examples` 绝对路径，并确认该目录存在。",
                "explain": [
                    {"target": "Path(__file__).resolve().parents[1]", "text": "`__file__` 是当前 `.py` 脚本自己的路径；先 `.resolve()` 转成绝对路径，再 `.parents[1]` 往上退两级拿到项目根目录，彻底摆脱当前终端所在工作目录的影响。"},
                    {"target": "root / 'examples'（用斜杠运算符拼接）", "text": "`pathlib` 重载了 `/` 运算符来拼路径，不用担心 Windows 的反斜杠 `\\` 和 macOS/Linux 的正斜杠 `/` 差异，也不用操心首尾多写或漏写斜杠。"},
                    {"target": "examples.is_dir() 存在性检查", "text": "在真正读取文件前先确认目录存在且类型正确，比等报错再排查更直观。"},
                ],
                "modify": [
                    {"change": "定位与当前脚本在同一级目录下的 `config.json`", "how": "把 `parents[1]` 改成 `parent`：`Path(__file__).resolve().parent / 'config.json'`。"},
                    {"change": "在拼接多级路径时传入变量", "how": "可以直接连续使用 `/`：`root / 'fixtures' / env_name / 'data.csv'`。"},
                ],
                "limits": "在交互式 Jupyter Notebook 或 REPL 环境中没有 `__file__` 变量，需改用 `Path.cwd()` 作为起点；此外 `resolve()` 会把软链接解析成真实物理路径。",
            },
            "read-write-text": {
                "title": "两行代码读写带中文的文本文件（自动开关文件不漏句柄）",
                "goal": "保存一段提示词（Prompt）或配置文件时，每次都写 `with open(..., 'w', encoding='utf-8') as f:` 略显啰嗦。`Path` 自带的 `write_text` 和 `read_text` 让你用一行完成写入、一行完成读取，而且自带安全关闭文件。",
                "result_summary": "将含中文的文本写入 `fixtures/prompt.txt` 并完整读回，确认内容包含“助手”。",
                "explain": [
                    {"target": "path.parent.mkdir(parents=True, exist_ok=True)", "text": "写文件前先把它的父目录建好，这是防止“目录不存在导致写入崩溃”的好习惯。"},
                    {"target": "encoding='utf-8'（显式指定编码）", "text": "Windows 系统默认编码往往不是 UTF-8，读写带中文的文本文件时务必显式写上 `encoding='utf-8'`，避免出现乱码或 `UnicodeDecodeError`。"},
                    {"target": "write_text / read_text 一站式收尾", "text": "底层会自动打开文件、写完或读完后立刻关闭文件句柄，适合几 KB 到几 MB 的常见文本、提示词、JSON 和 Markdown 文件。"},
                ],
                "modify": [
                    {"change": "改成追加写入而不是每次覆盖原文件", "how": "`write_text` 总是覆盖全文；需要追加日志时改用 `with path.open('a', encoding='utf-8') as f: f.write(...)`。"},
                    {"change": "读写图片、PDF 等二进制文件", "how": "换用 `path.write_bytes(data)` 和 `path.read_bytes()`，且不需要传 `encoding` 参数。"},
                ],
                "limits": "`read_text()` 会把整个文件一次性读进内存，不适合几百 MB 以上的超大日志文件；超大文件请改用 `with path.open(encoding='utf-8') as f:` 逐行迭代读取。",
            },
            "relative-to-workspace": {
                "title": "把冗长的本机绝对路径缩短成项目相对路径（方便日志与报告展示）",
                "goal": "在日志、前端页面或报错提示里直接打印 `/Users/alice/projects/app/fixtures/rel.txt` 既冗长又会暴露本机用户名。用 `relative_to()` 就能把项目根目录前缀裁掉，只保留干净的 `fixtures/rel.txt`。",
                "result_summary": "把文件的绝对路径裁切并统一为跨平台斜杠格式，输出 `fixtures/rel.txt`。",
                "explain": [
                    {"target": "两边都先 .resolve() 再做 relative_to", "text": "如果一条路径是相对路径、另一条是绝对路径，或者中间夹了 `..` 和软链接，直接 `relative_to` 会报错；两边先 `.resolve()` 统一基准是最稳的做法。"},
                    {"target": ".relative_to(root.resolve())", "text": "计算文件相对于工作区根目录的路径差值，把前缀去掉，只保留项目内部的相对层级。"},
                    {"target": ".as_posix() 统一成正斜杠", "text": "不管在 Windows 还是 macOS 上运行，都输出 `fixtures/rel.txt`，方便写入数据库、JSON 或前端展示。"},
                ],
                "modify": [
                    {"change": "当文件可能不在根目录内时避免程序直接崩溃", "how": "先用 `if target.is_relative_to(root):`（Python 3.9+）判断，不在目录内时保留原文件名或跳过。"},
                    {"change": "只展示相对路径的上一级目录", "how": "用 `rel.parent.as_posix()` 即可拿到 `fixtures`。"},
                ],
                "limits": "如果目标文件不在指定的 `root` 目录下面，`relative_to()` 会直接抛出 `ValueError`；需要跨目录计算带 `../` 的相对路径时，可改用 `os.path.relpath(f, root)`。",
            },
            "temp-dir-workspace": {
                "title": "创建用完自动销毁的临时工作目录（不留垃圾文件）",
                "goal": "写自动化脚本或跑测试时，经常需要临时落盘一些中间 JSON、解压文件或转码产物，事后忘了删就会堆满硬盘。把 `tempfile.TemporaryDirectory` 和 `Path` 配合使用，退出 `with` 代码块时整个临时目录会自动清理干净。",
                "result_summary": "在带 `agent-` 前缀的临时目录里成功写入 `out.json`，离开 `with` 块后该目录自动消失。",
                "explain": [
                    {"target": "with tempfile.TemporaryDirectory(prefix='agent-') as td", "text": "向操作系统申请一个独一无二的临时文件夹，`prefix` 参数让你在排查问题时一眼认出这是哪个程序建的目录。"},
                    {"target": "work = Path(td) 衔接 pathlib", "text": "`TemporaryDirectory` 返回的是普通字符串路径，包一层 `Path(td)` 后就可以继续丝滑地用 `/` 拼路径和 `write_text` 写文件。"},
                    {"target": "退出 with 块自动递归删除", "text": "不管是正常跑完还是中途抛异常退出，Python 都会自动把临时目录和里面的所有文件一并删掉。"},
                ],
                "modify": [
                    {"change": "调试时想暂时保留临时目录，进去看一眼中间文件", "how": "Python 3.12+ 可以传 `delete=False`；旧版本可在 `with` 块末尾加一句 `input('按回车继续清理...')` 暂停观察。"},
                    {"change": "指定把临时目录建在容量更大的外接硬盘上", "how": "传入 `dir='/你的大容量目录'` 参数，避免塞满系统盘 `/tmp`。"},
                ],
                "limits": "在 Windows 上如果临时目录里还有文件句柄没关闭，退出清理时可能触发权限报错；长期运行的服务仍建议监控临时盘空间，防止进程被强杀后残留目录。",
            },
        },
    },
    "stdlib/json": {
        "taxonomy": [
            {
                "id": "basics",
                "name": "JSON 文本与文件读写基础",
                "description": "把 Python 字典转成 JSON 字符串/文件再读回来，并学会让中文不乱码、排版更易读。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["roundtrip", "字典与文件互转"],
                    ["pretty", "中文直出与美化排版"],
                ],
            },
            {
                "id": "jsonl",
                "name": "逐行 JSON（JSONL）数据集处理",
                "description": "一行一条记录的 JSONL 读写、自动区分普通 JSON 与 JSONL，以及遇到损坏行时跳过不崩溃。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["rw", "逐行读写与格式识别"],
                    ["errors", "跳过损坏行并计数"],
                ],
            },
            {
                "id": "custom",
                "name": "特殊类型自定义转换",
                "description": "解决日期时间（datetime）、集合（set）存不进 JSON 的报错，以及读取时自动还原成自定义对象。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["encode", "保存特殊类型（default）"],
                    ["decode", "读取时自动还原（object_hook）"],
                ],
            },
            {
                "id": "control",
                "name": "紧凑输出与稳定排序",
                "description": "去掉多余空格并固定键顺序，生成体积更小、每次内容完全一致的 JSON（适合做缓存键或签名）。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["compact", "去空格与按字母排序"],
                ],
            },
        ],
        "cases": {
            "default-encoder-datetime": {
                "title": "把 datetime 日期和 set 集合也能存进 JSON（不报 TypeError）",
                "goal": "Python 原生 `json.dumps` 只认字典、列表、字符串、数字等基础类型，一旦字典里混了时间对象（`datetime`）或集合（`set`）就会直接报错。本案例教你用 `default=` 回调函数，遇到不认识的类型时自动转换成 JSON 支持的格式。",
                "result_summary": "把包含 UTC 时间和标签集合的字典成功转成 JSON 字符串，并能无损读回字典。",
                "explain": [
                    {"target": "default= 兜底转换函数", "text": "`json.dumps` 只有在遇到自己搞不定的类型时才会调用 `default(o)`，你可以在这里按类型定义转换规则，而不需要改动原始数据结构。"},
                    {"target": "datetime → isoformat()，set → sorted(o)", "text": "时间转成国际标准的 ISO 8601 字符串（如 `2026-12-14T00:00:00+00:00`），集合转成排好序的列表，既合法又保证了输出顺序稳定。"},
                    {"target": "末尾保留 raise TypeError(type(o))", "text": "对真正没预料到的未知类型继续报错，避免静默转换成奇怪的字符串掩盖 Bug。"},
                ],
                "modify": [
                    {"change": "同时支持 `pathlib.Path` 路径和 `Decimal` 金额", "how": "在 `default(o)` 里追加 `if isinstance(o, Path): return str(o)` 和 `if isinstance(o, Decimal): return float(o)`（高精度金额建议用 `str(o)`）。"},
                    {"change": "只是临时打印调试，不想写完整转换函数", "how": "可以直接传 `json.dumps(obj, default=str, ensure_ascii=False)`，把所有不认识的对象粗略转成字符串查看。"},
                ],
                "limits": "`default=` 只负责“存进去”，读回来时 `ts` 仍是字符串、`tags` 仍是列表；如果希望读回来自动变回 `datetime` 对象，需要配合读取侧解析或使用 Pydantic。",
            },
            "detect-json-vs-jsonl": {
                "title": "自动判断一个文件是普通 JSON 还是逐行 JSONL",
                "goal": "接手外部数据集或接口导出文件时，后缀有时写得不规范：有的整个文件是一个大 JSON，有的是每行一条独立 JSON 的 JSONL（JSON Lines，大模型微调与日志最常用格式）。本案例先试整体解析，失败再逐行解析，自动识别文件类型。",
                "result_summary": "准确区分单个 JSON 对象文件与多行 JSONL 文件，分别返回 `'json'` 和 `'jsonl'`。",
                "explain": [
                    {"target": "先整体 json.loads(text) 试探", "text": "如果整个文件内容本身就是一个合法的 JSON（哪怕它带缩进跨了很多行），第一次 `loads` 就会直接成功，判定为 `'json'`。"},
                    {"target": "捕获 JSONDecodeError 后转逐行验证", "text": "JSONL 因为有多行并列对象，整体解析必然报 `Extra data` 错误；此时逐行 `json.loads(line)`，只要非空行全部合法且至少有一行，就判定为 `'jsonl'`。"},
                    {"target": "忽略空行（if not line.strip(): continue）", "text": "真实文件末尾常带空行，跳过纯空白行可以防止误判文件损坏。"},
                ],
                "modify": [
                    {"change": "对几百 MB 的大文件做快速识别，不把全文读进内存", "how": "只读取前 20 行做探测，或者流式逐行检查，避免 `read_text()` 占满内存。"},
                    {"change": "遇到既不是 JSON 也不是 JSONL 的文件时返回 `'unknown'`", "how": "在逐行解析外层再包一层 `try/except json.JSONDecodeError: return 'unknown'`。"},
                ],
                "limits": "如果一个 JSONL 文件恰好只有 1 行记录，它本身也是合法的单 JSON，本逻辑会判定为 `'json'`；另外多行格式化的 JSON 数组（`[...]`）也会正确归类为 `'json'` 而非 `'jsonl'`。",
            },
            "jsonl-skip-bad-line": {
                "title": "读取 JSONL 数据集时跳过损坏行并统计成功/失败数量",
                "goal": "清洗爬虫日志或大模型批量推理结果时，几万行 JSONL 里偶尔混进一两行截断的残缺文本，如果直接读就会整批崩溃。本案例在循环里捕获 `JSONDecodeError`，记录行号并跳过坏行，让其余好数据顺利入库。",
                "result_summary": "跳过第 2 行的非法文本 `not-json`，保留 2 条有效记录并准确统计出 `good=2, bad=1`。",
                "explain": [
                    {"target": "enumerate(..., 1) 从 1 开始记行号", "text": "文本编辑器的行号是从 1 开始的，带上行号打印报错信息，事后排查原文件能一眼定位到具体哪一行坏了。"},
                    {"target": "单行 try / except json.JSONDecodeError", "text": "把异常捕获收紧在单行解析内部，坏一行只影响这一行，`good` 列表和后续行的读取完全不受干扰。"},
                    {"target": "打印 e.msg 与统计 bad 计数", "text": "既有可读的失败原因，又能汇总坏行总数，方便在任务结束时判断数据质量是否超标。"},
                ],
                "modify": [
                    {"change": "把坏行单独保存到“隔离区文件”方便人工复查", "how": "打开一个 `quarantine.txt`，在 `except` 分支里把 `f'L{i}: {line}\n'` 写进去。"},
                    {"change": "当坏行比例超过 5% 时主动中止任务", "how": "读完后检查 `if bad / (len(good) + bad) > 0.05: raise RuntimeError('坏行过多')`。"},
                ],
                "limits": "本示例为了简洁用了 `read_text().splitlines()` 一次性读入；如果文件超过几百 MB，应改成 `with path.open(encoding='utf-8') as f: for i, line in enumerate(f, 1):` 逐行流式读取以节省内存。",
            },
            "jsonl-write-read": {
                "title": "写入并逐行读取 JSONL 数据集（大模型微调与日志标准格式）",
                "goal": "相比把几万条数据塞进一个大列表存成普通 JSON，JSONL（每行一条独立 JSON 对象）支持边生成边追加写入、边读边处理，不占内存。本案例演示最规范的 JSONL 写入与流式读回写法。",
                "result_summary": "把 3 条样本逐行写入 `fixtures/samples.jsonl`，再逐行读回并验证与原列表完全一致。",
                "explain": [
                    {"target": "每条记录 dumps 后加换行符 '\\n'", "text": "JSONL 的核心约定就是“一条记录严格占一行”，写入时用 `json.dumps(row, ensure_ascii=False) + '\\n'` 确保中文直出且每条独占一行。"},
                    {"target": "with path.open(...) 逐行流式读取", "text": "用 `for line in f:` 一行一行从磁盘读，哪怕文件有 10 GB，内存里同一时刻也只存当前这一行，完全不会撑爆内存。"},
                    {"target": "先 line.strip() 再跳过空行", "text": "去掉行尾换行符并过滤掉末尾可能多出来的空行，再交给 `json.loads(line)` 转回字典。"},
                ],
                "modify": [
                    {"change": "往已有的 JSONL 日志末尾不断追加新记录", "how": "把打开模式从 `'w'` 改成 `'a'`（append），即可在不重写旧数据的情况下持续追加。"},
                    {"change": "按需一边读一边处理（写成生成器函数）", "how": "把 `loaded.append(...)` 改成 `yield json.loads(line)`，调用方就能用 `for row in iter_jsonl(path):` 零内存积压地消费数据。"},
                ],
                "limits": "写 JSONL 时绝不能传 `indent=2`，否则一条记录会被拆成多行破坏格式；字符串字段内部如果有换行符，`json.dumps` 会自动转义成 `\\n`，无需手动处理。",
            },
            "load-dump-file": {
                "title": "把配置字典直接存成 .json 文件，再完整读回内存",
                "goal": "项目里的模型参数、用户偏好或状态快照最适合存成一个独立的 `.json` 文件。注意区分 `json.dump`（直接操作文件对象）和 `json.dumps`（转成字符串），本案例演示标准的 UTF-8 文件读写往返。",
                "result_summary": "把配置字典美化写入 `fixtures/config.json`，重新读回后与原始字典完全相等。",
                "explain": [
                    {"target": "json.dump(data, f, ...) vs json.dumps(data)", "text": "名字少一个 `s` 的 `dump` / `load` 直接对接文件句柄 `f`，适合读写磁盘上的单个 JSON 文件；带 `s`（string）的 `dumps` / `loads` 则用于内存字符串转换。"},
                    {"target": "ensure_ascii=False, indent=2", "text": "保存人类要打开查看或手动编辑的配置文件时，加上这两个参数既能保留中文不变成 `\\uXXXX`，又能有清晰的 2 空格缩进排版。"},
                    {"target": "with path.open(..., encoding='utf-8') as f", "text": "用 `with` 上下文管理器确保写完立刻刷盘并关闭文件，防止数据停留在缓冲区没真正写进去。"},
                ],
                "modify": [
                    {"change": "防止写入中途断电把原配置文件写坏（原子写入）", "how": "先写到同目录的 `config.json.tmp`，写完关闭后再用 `tmp_path.replace(path)` 一次性替换原文件。"},
                    {"change": "配置文件不存在时自动使用默认配置", "how": "读取前先判断 `if not path.exists(): return DEFAULT_CONFIG`。"},
                ],
                "limits": "`json.load()` 会把整个文件一次性解析进内存，适合配置文件或中小型数据；如果文件是上百万条记录的数据集，请改用 JSONL 逐行流式读写。",
            },
            "loads-dumps-roundtrip": {
                "title": "把带中文的字典转成 JSON 字符串，再解析回 Python 字典",
                "goal": "调接口发消息、存数据库字段或做日志打印时，经常需要把 Python 字典序列化（转成文本字符串）再反序列化（还原成字典）。本案例用一条含中文的对话消息演示最基础的 `dumps` / `loads` 往返。",
                "result_summary": "输出保留中文的 JSON 字符串 `{\"role\": \"user\", \"content\": \"你好\"}`，并无损解析回原字典。",
                "explain": [
                    {"target": "json.dumps(obj, ensure_ascii=False)", "text": "`dumps`（dump string）把字典变成 JSON 文本；默认 `ensure_ascii=True` 会把“你好”转义成 `\\u4f60\\u597d`，改成 `False` 就能直接输出可读中文。"},
                    {"target": "json.loads(s)", "text": "`loads`（load string）把合法的 JSON 文本还原回 Python 字典/列表/数字/布尔值，且能自动识别双引号、`true`/`false` 和 `null`（对应 Python 的 `True`/`False`/`None`）。"},
                    {"target": "assert back == obj 往返验证", "text": "确认序列化再反序列化后数据结构和值完全没有走样。"},
                ],
                "modify": [
                    {"change": "安全解析外部传来的不可信 JSON 字符串", "how": "用 `try: data = json.loads(s) except json.JSONDecodeError:` 兜底，避免脏数据让程序崩掉。"},
                    {"change": "把 JSON 数组字符串解析成 Python 列表", "how": "`json.loads('[1, 2, \"三\"]')` 同样直接返回 Python `list`。"},
                ],
                "limits": "Python 标准库 `json` 默认允许 `NaN` 和 `Infinity`（这其实不符合严格 JSON 标准，前端 JS 解析会报错）；对外接口建议传 `allow_nan=False` 提前拦截非法浮点值。",
            },
            "object-hook-tag": {
                "title": "用 object_hook 在读取 JSON 时自动把带标记的字典还原成自定义对象",
                "goal": "JSON 本身没有元组、枚举或自定义类的概念，直接读回来全是一层层普通字典。如果约定好一个类型标记字段（如 `\"__type__\": \"tool\"`），就能借助 `object_hook` 在解析瞬间把它自动组装回你想要的结构。",
                "result_summary": "读取含 `\"__type__\": \"tool\"` 的 JSON 字符串后，直接得到 Python 元组 `('tool', 'search')`。",
                "explain": [
                    {"target": "object_hook=hook（解析拦截钩子）", "text": "`json.loads` 每解析出一个 JSON 对象（字典），都会先把它交给 `hook(d)` 过一遍，你返回什么，最终结果里对应的位置就是什么。"},
                    {"target": "按 __type__ 精确匹配，其余原样 return d", "text": "只转换带特定标签的对象，不带标签的普通字典必须原样 `return d`，否则其他字段会全部变成 `None`。"},
                    {"target": "与 default= 成对使用", "text": "保存时用 `default=` 给特殊对象打上 `__type__` 标签，读取时用 `object_hook=` 还原，就能实现完整自定义对象往返。"},
                ],
                "modify": [
                    {"change": "把带 `__type__: 'datetime'` 的字典自动还原成 `datetime` 对象", "how": "在 `hook` 里加上 `if d.get('__type__') == 'datetime': return datetime.fromisoformat(d['value'])`。"},
                    {"change": "还原成 `dataclass` 实例而不是元组", "how": "在 `hook` 里返回 `ToolCall(name=d['name'])`，后续代码就能直接点属性访问。"},
                ],
                "limits": "如果 JSON 嵌套多层，底层子对象会先触发 `object_hook`，外层再触发；千万不要在 `object_hook` 里把用户输入直接丢给 `eval()` 或动态导入任意类，以免引入安全漏洞。",
            },
            "pretty-indent-ascii": {
                "title": "对比“人类易读的中文美化版”与“纯 ASCII 转义版”两种 JSON 输出",
                "goal": "为什么别人打印的 JSON 一堆 `\\u5f02\\u6b65` 根本看不懂，还全挤在一行？其实就差两个参数：`indent=2` 控制换行缩进，`ensure_ascii=False` 决定中文是直接显示还是转义成 Unicode 编码。本案例把两种效果直观对比出来。",
                "result_summary": "美化版清晰展示带缩进的中文内容，转义版则把中文转成了 `\\u` 开头的纯 ASCII 字符。",
                "explain": [
                    {"target": "indent=2（两空格缩进换行）", "text": "让每个层级自动换行并缩进 2 个空格，调试日志、写配置文件或给人工核对数据时一眼就能看清嵌套结构。"},
                    {"target": "ensure_ascii=False（保留中文原文）", "text": "只要目标文件或终端支持 UTF-8（现代系统基本都支持），关闭 ASCII 转义能让中文更易读，同时还比 `\\uXXXX` 省下将近一半体积。"},
                    {"target": "何时保留 ensure_ascii=True", "text": "如果下游是极其老旧的只认纯英文字符的传输通道或 HTTP Header，保持默认 `ensure_ascii=True` 可以保证不出现编码乱码。"},
                ],
                "modify": [
                    {"change": "用 4 个空格缩进，或者用 Tab 缩进", "how": "分别传 `indent=4` 或 `indent='\\t'`。"},
                    {"change": "在终端调试大模型返回的复杂 JSON 时快速美化打印", "how": "封装一句 `print(json.dumps(resp, ensure_ascii=False, indent=2))`。"},
                ],
                "limits": "加上 `indent` 会引入大量换行和空格，绝对不要用于 JSONL（会破坏每行一条的格式），也不建议在高频网络接口里开启以节省带宽。",
            },
            "sort-keys-separators": {
                "title": "固定键排序并去掉多余空格：生成可做缓存键或哈希的“唯一标准 JSON”",
                "goal": "在 Python 里 `{\"b\": 2, \"a\": 1}` 和 `{\"a\": 1, \"b\": 2}` 逻辑上完全一样，但直接转成字符串却不相等——拿它做缓存键（Cache Key）或算 MD5/SHA256 签名就会命中失败。本案例用 `sort_keys=True` 和 `separators=(',', ':')` 生成紧凑且永远一致的标准串。",
                "result_summary": "无论原字典键顺序如何，都稳定输出无多余空格的 `{\"a\":1,\"b\":2}`。",
                "explain": [
                    {"target": "sort_keys=True（按键名字母表排序）", "text": "递归把所有层级的字典键按字母顺序排好，彻底消除键插入顺序不同带来的字符串差异。"},
                    {"target": "separators=(',', ':')（去掉冒号和逗号后的默认空格）", "text": "`json.dumps` 默认会在逗号和冒号后各加一个空格（`(', ', ': ')`）；改成无空格分隔符后体积更小，也和多数语言的标准紧凑格式一致。"},
                    {"target": "适合做缓存键、去重指纹与接口签名", "text": "把这样生成的字符串再做一次 `hashlib.sha256(...)`，就能稳定地给任意复杂请求参数生成唯一指纹。"},
                ],
                "modify": [
                    {"change": "直接算出这条参数的 SHA-256 缓存键", "how": "引入 `hashlib`，接一句 `key = hashlib.sha256(s.encode('utf-8')).hexdigest()`。"},
                    {"change": "里面包含中文时也保持紧凑可读", "how": "再叠加一个参数 `ensure_ascii=False`。"},
                ],
                "limits": "`sort_keys=True` 要求字典的键全部是可比较的类型（JSON 规范本身也要求键为字符串）；另外注意列表（`list`）里的元素顺序不会被排序，如果列表顺序不影响语义，需在序列化前手动 `sorted()`。",
            },
        },
    },
    "stdlib/asyncio": {
        "taxonomy": [
            {
                "id": "fanout",
                "name": "同时发多路请求与控制并发数",
                "description": "把多路耗时等待（如多次大模型/接口调用）改成同时发出大幅提速，并学会限制最大并发数和“谁先回来先处理谁”。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["gather", "同时发出并汇总（gather）"],
                    ["limit", "限制最大并发数（Semaphore）"],
                    ["as-completed", "谁先完成先处理谁"],
                ],
            },
            {
                "id": "timeout-cancel",
                "name": "超时兜底与优雅取消任务",
                "description": "给慢接口设死线防止无限卡死，并在中途取消长任务时安全做好收尾清理。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["timeout", "超时自动中断（wait_for）"],
                    ["cancel", "主动取消并做清理"],
                ],
            },
            {
                "id": "pipeline",
                "name": "任务队列与状态协同",
                "description": "用异步队列把“产生任务”和“处理任务”解耦成流水线，用信号灯等初始化完成后再统一放行。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["queue", "生产者-消费者队列（Queue）"],
                    ["event", "等就绪信号再开工（Event）"],
                ],
            },
            {
                "id": "bridge",
                "name": "老同步代码桥接与流式输出",
                "description": "把会卡死异步循环的重计算函数挪到后台线程跑，以及用 `async for` 逐段接收大模型流式回答。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["executor", "把耗时计算挪进后台线程"],
                    ["stream", "逐段接收流式输出（async for）"],
                ],
            },
            {
                "id": "errors",
                "name": "部分失败不拖垮整批",
                "description": "一批并发任务里个别报错时，照常拿回其他成功结果，并把异常单独收集起来排查。",
                "color": "lilac",
                "kind": "outcome",
                "groups": [
                    ["partial-fail", "收集部分失败继续汇总"],
                ],
            },
        ],
        "cases": {
            "as-completed-stream": {
                "title": "谁先跑完就先处理谁（as_completed），不必傻等最慢的那一个",
                "goal": "同时发出 3 个快慢不一的请求时，如果用 `gather` 必须等最慢的那个回来才能一起处理；如果你希望快的任务一返回就立刻展示给用户或落盘入库，用 `asyncio.as_completed` 就能按完成先后逐个收割结果。",
                "result_summary": "耗时最短的 `fast` 最先被打印和收集，接着是 `mid` 和 `slow`，三个结果全部收齐。",
                "explain": [
                    {"target": "asyncio.create_task(...) 提前启动后台任务", "text": "先把 3 个耗时不同的协程包装成并发任务一起起跑，它们会在事件循环里同时倒计时。"},
                    {"target": "for fut in asyncio.as_completed(tasks):", "text": "返回一个按完成先后吐出结果的迭代器；谁先跑完，下一轮循环里 `await fut` 就立刻拿到谁的返回值，不用干等慢任务。"},
                    {"target": "与 gather 的核心分工", "text": "需要结果严格按提交顺序一一对应时用 `gather`；追求首字/首条最快响应、边跑边落盘时用 `as_completed`。"},
                ],
                "modify": [
                    {"change": "单个任务失败时不中断后面其他已完成的结果", "how": "在 `await fut` 外层包上 `try ... except Exception as e:`，记录失败后继续循环收割下一个。"},
                    {"change": "结果返回后还想知道它对应原来的哪条输入", "how": "让 `job` 返回 `(item_id, result)` 元组，这样不管先回来谁都能对上号。"},
                ],
                "limits": "`as_completed` 不保留原始提交顺序；此外如果只想要“最快的那一个结果、其余全部丢弃”，应改用 `asyncio.wait(..., return_when=asyncio.FIRST_COMPLETED)` 并手动取消剩余任务。",
            },
            "async-stream-chunks": {
                "title": "用 async for 逐段接收并拼装大模型流式输出（打字机效果）",
                "goal": "调用大模型接口开启流式输出（streaming）时，服务端不会等整段话说完才返回，而是每生成几个字就吐出一小块（chunk）。本案例演示如何写一个异步生成器模拟吐字，并在主流程里用 `async for` 边收边拼出完整回答。",
                "result_summary": "依次收到 5 个文本片段，最终无缝拼接成完整字符串 `Hello, Agent!`。",
                "explain": [
                    {"target": "async def 搭配 yield（异步生成器）", "text": "函数里既有 `await` 又有 `yield` 就是一个异步生成器：每等来一小段文本就立刻交出去，而不是攒齐整个列表再返回。"},
                    {"target": "async for c in stream_answer('Agent'):", "text": "普通 `for` 只能在同步循环里跑，`async for` 会在等下一段文本的间隙把控制权让给事件循环，让其他任务也能同时推进。"},
                    {"target": "边收边用 + 最后 ''.join(chunks)", "text": "收到每个片段时可以立刻推给前端展示打字机效果，同时存进 `chunks` 列表，结束后用 `''.join` 高效拼成完整文本用于存档。"},
                ],
                "modify": [
                    {"change": "在终端实时打出像 ChatGPT 一样的打字机效果", "how": "把 `print('chunk:', repr(c))` 改成 `print(c, end='', flush=True)`。"},
                    {"change": "在收到特定关键词时提前中止流式读取", "how": "在 `async for` 循环内判断条件后直接 `break`，就能提前停止消费后续片段。"},
                ],
                "limits": "部分第三方 SDK 采用回调函数而非异步生成器来推送流式片段；遇到回调式接口时，通常要配合 `asyncio.Queue` 把回调里收到的片段转成 `async for` 流。",
            },
            "cancel-task-cleanup": {
                "title": "中途取消长时间运行的任务，并在取消路径里做好收尾清理",
                "goal": "用户点了“停止生成”或主任务已经超时，后台还在跑的协程不能不管不顾地泄露资源。本案例演示如何用 `task.cancel()` 发送取消信号，并在任务内部捕获 `asyncio.CancelledError` 完成清理工作。",
                "result_summary": "长任务在 0.02 秒后被取消，内部清理逻辑被准确执行 1 次，`task.cancelled()` 返回 `True`。",
                "explain": [
                    {"target": "task.cancel() 发送取消请求", "text": "调用后不会暴力杀线程，而是会在任务下一次停在 `await` 处时向它注入一个 `asyncio.CancelledError` 异常，让它有机会体面退出。"},
                    {"target": "捕获 CancelledError 清理后必须重新 raise", "text": "在 `except asyncio.CancelledError:` 里做完释放锁、关连接或记日志后，务必再 `raise` 出去——如果吞掉它，外部就会误以为任务正常结束了，取消状态也会失效。"},
                    {"target": "await task 确认清理真正完成", "text": "发完 `cancel()` 后再 `await task`（并捕获 `CancelledError`），可以确保任务里的清理代码已经执行完毕，避免程序直接退出把清理逻辑截断。"},
                ],
                "modify": [
                    {"change": "不管正常结束、报错还是被取消都要释放资源", "how": "把清理代码放进 `finally:` 块（例如关闭文件或数据库连接），这样连 `raise` 都不用操心，Python 会自动继续传播取消异常。"},
                    {"change": "取消前给清理动作留一点异步收尾时间（如写一条取消日志）", "how": "在 `except asyncio.CancelledError:` 里可以 `await` 短暂的清理协程，但要避免再做耗时的重操作。"},
                ],
                "limits": "`cancel()` 只能在任务遇到 `await` 挂起点时生效，如果任务正卡在一个纯同步的死循环或阻塞 IO 里，取消信号无法立刻打断它；另外 Python 3.11+ 新增了更结构化的 `asyncio.TaskGroup`。",
            },
            "event-ready-signal": {
                "title": "用 asyncio.Event 当“起跑发令枪”：等初始化就绪后再批量发请求",
                "goal": "很多程序启动时需要先拉取配置、建立连接池或预热模型客户端，其他批量任务必须等这一步完成才能开工。与其写笨拙的 `while not ready: sleep(0.1)` 轮询，不如用 `asyncio.Event` 实现零浪费的“绿灯放行”。",
                "result_summary": "批处理协程先挂起等待，待 `warmup` 打印“客户端就绪”并亮绿灯后立刻执行，返回 `['ok1', 'ok2']`。",
                "explain": [
                    {"target": "ready = asyncio.Event()（状态信号灯）", "text": "内部只维护一个布尔开关，初始为未就绪（红灯）。多个等待方可以同时盯着同一盏灯。"},
                    {"target": "await ready.wait()（挂起等待不占 CPU）", "text": "如果是红灯，当前协程会直接挂起让出 CPU；一旦亮绿灯，所有等在这盏灯前的协程会被瞬间全部唤醒继续执行。"},
                    {"target": "ready.set()（点亮绿灯）", "text": "初始化完成后调一次 `set()`，之后哪怕又有新任务来调 `wait()`，也会立刻通过不再阻塞。"},
                ],
                "modify": [
                    {"change": "需要重新进入“等待中”状态（比如连接断开重连）", "how": "调用 `ready.clear()` 把信号灯重新拨回红灯，重连成功后再 `ready.set()`。"},
                    {"change": "防止初始化永远失败导致等待方无限卡死", "how": "给等待加上超时：`await asyncio.wait_for(ready.wait(), timeout=5.0)`。"},
                ],
                "limits": "`asyncio.Event` 只传递“好了没”这一位布尔信号，不能附带具体数据；如果既要通知就绪又要把结果对象传过去，请改用 `asyncio.Future` 或 `asyncio.Queue`。",
            },
            "gather-llm-fanout": {
                "title": "用 asyncio.gather 同时发出 5 路请求，把串行 0.25 秒压缩到约 0.05 秒",
                "goal": "如果你要调 5 次大模型或 5 个外部 API，写普通 `for` 循环一个等完再发下一个，总耗时就是 5 次相加。用 `asyncio.gather` 把它们同时发出去，等待网络回包的空闲时间互相重叠，总耗时接近最慢那一次的耗时。",
                "result_summary": "同时跑完 5 路模拟调用并按提交顺序收齐全部结果，总耗时显著小于串行累加的 0.25 秒。",
                "explain": [
                    {"target": "asyncio.gather(*(mock_llm(p) for p in prompts))", "text": "星号 `*` 把生成器里的 5 个协程拆开传给 `gather`，让事件循环同时把它们全部派发出去，最后统一等待全部完成。"},
                    {"target": "严格保留原始顺序", "text": "不管后台哪一路先回来，`results` 列表里的顺序一定和 `prompts` 的提交顺序一一对应，方便直接和原数据对齐。"},
                    {"target": "为什么并发能省时间", "text": "调网络接口或大模型时，99% 的时间程序都在干等远端回复；`await` 在等待期间会把 CPU 腾出来去发下一个请求，从而大幅缩短总等待时间。"},
                ],
                "modify": [
                    {"change": "同时并发 50 路时避免把对方接口打爆", "how": "配合 `asyncio.Semaphore(5)` 包住单次调用，把最大同时在途请求数压在 5 以内（参见本库的限流案例）。"},
                    {"change": "把模拟函数换成真实异步 HTTP 请求", "how": "用 `httpx.AsyncClient` 的 `await client.post(...)` 替换 `asyncio.sleep(delay)`。"},
                ],
                "limits": "`asyncio.gather` 只能加速“异步可等待”的 IO 操作；如果你在 `async def` 里误用了同步阻塞库（如 `requests.get` 或 `time.sleep`），整个事件循环会被卡住，并发会退化成串行。",
            },
            "gather-return-exceptions": {
                "title": "并发批量调用时容忍个别失败（return_exceptions=True），不拖垮整批结果",
                "goal": "默认情况下，`asyncio.gather` 只要有一路任务报错，就会立刻向上抛异常，导致其他已经成功的结果也拿不到。加上 `return_exceptions=True` 后，异常会被当成普通元素放进返回列表，让你轻松把“成功的”和“失败的”分开处理。",
                "result_summary": "3 路工具调用中 `bad` 抛出 `ValueError`，但 `search` 和 `calc` 的成功结果依然完整收回。",
                "explain": [
                    {"target": "return_exceptions=True（把异常收进结果列表）", "text": "开启后，单路协程抛出的异常不会被直接炸到外层，而是原样占据结果列表里对应的位置，保证其余任务不受牵连。"},
                    {"target": "isinstance(r, BaseException) 分拣成败", "text": "遍历返回列表时，用 `isinstance(r, BaseException)` 就能把成功的返回值和失败的异常对象干净地分成两拨。"},
                    {"target": "适合多源检索与 Agent 多工具并行", "text": "比如同时查搜索引擎、知识库和计算器，哪怕其中一个挂了，另外两个的结果依然可以用来继续回答用户。"},
                ],
                "modify": [
                    {"change": "同时把失败任务的名字和报错原因记录下来", "how": "用 `for name, r in zip(names, results):` 配对遍历，遇到异常时打印 `f'{name} 失败: {r}'`。"},
                    {"change": "只对失败的那几项自动重试一次", "how": "筛出 `failed_names = [n for n, r in zip(names, results) if isinstance(r, Exception)]`，再对 `failed_names` 跑一轮 `gather`。"},
                ],
                "limits": "注意 `BaseException` 也包含 `CancelledError` 和 `KeyboardInterrupt`；在生产代码里过滤业务错误时，通常建议只捕获 `Exception`（或显式放行 `CancelledError`），以免误吞系统取消信号。",
            },
            "queue-producer-consumer": {
                "title": "用 asyncio.Queue 搭建“生产者-消费者”异步流水线",
                "goal": "当任务不断产生（比如爬虫发现新网页、用户不断发来待处理的 Prompt），而后台推理或入库的速度有限时，直接全部 `gather` 会撑爆内存。用 `asyncio.Queue` 在中间放一个传送带：上游往里放，下游按自己节奏取，彼此互不卡壳。",
                "result_summary": "生产者把 `a/b/c` 依次放进队列，消费者逐条取出加工成 `ans:a`、`ans:b`、`ans:c`，收到哨兵 `None` 后优雅停机。",
                "explain": [
                    {"target": "await q.put(item) 与 await q.get()", "text": "队列就像一条异步传送带：队列空时消费者会自动挂起等待不空转；如果给队列设了上限（`maxsize`），队列满时生产者也会自动减速等待，实现天然的“背压”保护。"},
                    {"target": "None 哨兵（结束暗号）", "text": "消费者是个 `while True:` 循环，不知道什么时候才算全部发完；生产者发完所有真实数据后放一个约定的 `None` 进去，消费者一拿到就知道可以下班了。"},
                    {"target": "finally 里的 q.task_done()（若配合 q.join()）", "text": "每处理完一条消息在 `finally` 里报一次完成，确保即使某条处理报错也不会让外部等队列清空的 `q.join()` 永远死等。"},
                ],
                "modify": [
                    {"change": "开 3 个消费者同时并行干活提速", "how": "用 `gather` 启动 3 个 `consumer`，但别忘了生产者结束时也要往队列里放 3 个 `None` 哨兵（每个消费者领一个下班）。"},
                    {"change": "防止上游生产太快撑爆内存", "how": "初始化时写成 `asyncio.Queue(maxsize=100)`，队列攒满 100 条时生产者会自动等下游消化。"},
                ],
                "limits": "`asyncio.Queue` 只能在同一个事件循环、同一个进程内部使用；如果跨线程请用 `queue.Queue`，如果跨进程请用 `multiprocessing.Queue` 或 Redis 队列。",
            },
            "run-in-executor-cpu": {
                "title": "用 run_in_executor 把耗时同步计算挪进后台线程，不卡死主事件循环",
                "goal": "在异步程序里，一旦调用了一个纯同步的耗时函数（比如本地分词、图片压缩、旧版同步数据库驱动），整个事件循环会被彻底冻住，其他协程连心跳都跑不动。用 `loop.run_in_executor(None, ...)` 可以把它丢给后台线程池去算，主循环继续丝滑运转。",
                "result_summary": "后台线程执行忙等分词计算返回结果 4，同时主循环里的 `ticker` 协程照常准时推进（`marker['tick'] == True`）。",
                "explain": [
                    {"target": "loop.run_in_executor(None, fn, *args)", "text": "第一个参数传 `None` 表示使用 Python 默认的线程池（`ThreadPoolExecutor`）；它会返回一个可 `await` 的对象，把同步阻塞函数无缝变成异步等待。"},
                    {"target": "ticker 协程证明事件循环没有被冻住", "text": "如果在 `async def` 里直接调 `cpu_count_tokens()`，整个循环会卡到算完为止；放进 executor 后，`ticker` 能在 0.01 秒时正常插队执行。"},
                    {"target": "Python 3.9+ 更短的语法糖", "text": "如果不需要自定义线程池，现代代码也可以直接写 `await asyncio.to_thread(cpu_count_tokens, text)`，底层做的就是同一件事。"},
                ],
                "modify": [
                    {"change": "用更简洁的 `asyncio.to_thread` 写法", "how": "把 `loop.run_in_executor(None, cpu_count_tokens, text)` 替换成 `asyncio.to_thread(cpu_count_tokens, text)`，还能直接传关键字参数。"},
                    {"change": "真正榨干多核 CPU（绕开 Python GIL 锁）", "how": "把第一个参数 `None` 换成 `concurrent.futures.ProcessPoolExecutor()`，把纯计算任务丢进多进程池。"},
                ],
                "limits": "默认线程池受 Python 全局解释器锁（GIL）限制，适合“同步网络/磁盘 IO”或“会释放 GIL 的 C 扩展（如 NumPy/Pillow）”；纯 Python 密集循环计算要想真正多核并行，需换成 `ProcessPoolExecutor`。",
            },
            "semaphore-rate-limit": {
                "title": "用 Semaphore（信号量）限流：不管提交多少任务，同时最多只跑 2 路",
                "goal": "调大模型或外部 API 时，通常有并发上限（比如同时最多 2 路或 5 路），一次把 100 个任务全丢进 `gather` 会瞬间触发 429 限流报错。`asyncio.Semaphore(2)` 就像只有 2 张通行证的闸机，拿到证才能发请求，用完还回去下一个人再进。",
                "result_summary": "6 个并发任务全部顺利跑完，全程实时监测到的峰值并发数严格不超过 2。",
                "explain": [
                    {"target": "sem = asyncio.Semaphore(2)（发 2 张通行证）", "text": "括号里的数字就是允许同时进入临界区的最大任务数；本案例设为 2，确保任何时刻最多只有 2 个接口调用在同时进行。"},
                    {"target": "async with sem:（自动领证与还证）", "text": "进入 `async with` 时自动领一张通行证（没证就排队挂起），离开代码块时——哪怕里面抛了异常——也会自动归还通行证，绝不死锁。"},
                    {"target": "与 gather 搭配的黄金组合", "text": "外层照样用 `gather` 提交整批 6 个（甚至上千个）任务，内层靠 `sem` 稳稳把并发压在安全红线内。"},
                ],
                "modify": [
                    {"change": "把最大并发上限提高到 5 路", "how": "只需把 `asyncio.Semaphore(2)` 改成 `asyncio.Semaphore(5)`。"},
                    {"change": "同时限制“每秒请求数（QPS）”而不仅是并发数", "how": "在 `async with sem:` 内接口返回后补一句 `await asyncio.sleep(0.2)`，或者引入令牌桶限流库（如 `aiolimiter`）。"},
                ],
                "limits": "`asyncio.Semaphore` 只限制当前这一个 Python 进程内的并发数；如果你同时起了多个服务实例或共用同一个 API Key，仍需配合远端限流或重试退避策略。",
            },
            "wait-for-timeout": {
                "title": "给慢接口设超时红线（wait_for）：到点自动中断并抛 TimeoutError",
                "goal": "外部工具或大模型偶尔会“卡死不回包”，如果不设超时，整条业务流程就会无限挂在那里。用 `asyncio.wait_for(coro, timeout=...)` 给调用加上倒计时，超时立刻抛出 `TimeoutError` 并自动取消底层慢任务。",
                "result_summary": "耗时 1 秒的慢调用在 0.05 秒时触发 `TimeoutError` 被捕获，而 0.01 秒的快调用在 0.5 秒超时内正常返回 `ok`。",
                "explain": [
                    {"target": "asyncio.wait_for(slow_tool(), timeout=0.05)", "text": "给任意异步调用套上一个秒表；如果 0.05 秒内没拿到结果，它会自动向底层任务发取消信号，并向调用方抛出 `asyncio.TimeoutError`。"},
                    {"target": "超时捕获后走降级兜底", "text": "在 `except asyncio.TimeoutError:` 里可以切换备用模型、返回缓存结果或给用户友好的超时提示，避免页面一直转圈。"},
                    {"target": "快调用零额外延迟", "text": "对照实验表明，只要任务在倒计时结束前完成，`wait_for` 会立刻把返回值交给你，不会多等一毫秒。"},
                ],
                "modify": [
                    {"change": "Python 3.11+ 用更现代的上下文超时语法", "how": "写成 `async with asyncio.timeout(0.05): await slow_tool()`，一次就能给多行连续 `await` 设总超时。"},
                    {"change": "超时后自动返回默认值而不是中断程序", "how": "在 `except asyncio.TimeoutError:` 分支里赋值 `result = 'fallback'` 继续往下走。"},
                ],
                "limits": "`wait_for` 超时会尝试取消底层协程，但如果底层调用的是不响应取消的同步阻塞代码，线程可能仍在后台继续运行；另外 Python 3.11+ 中 `asyncio.TimeoutError` 已统一为内置 `TimeoutError` 的别名。",
            },
        },
    },
    "stdlib/sqlite3": {
        "taxonomy": [
            {
                "id": "crud",
                "name": "建表、增删改查与统计",
                "description": "用 Python 内置的轻量级单文件数据库建表、安全防注入查询、批量写入、多表关联和分组汇总。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["create", "建表与写入"],
                    ["param", "防注入参数查询"],
                    ["many", "一次批量插入多行"],
                    ["join", "两张表关联查询（JOIN）"],
                    ["agg", "按类别分组统计（GROUP BY）"],
                ],
            },
            {
                "id": "tx",
                "name": "事务提交与出错撤销",
                "description": "把多步改动打包成一个整体：全成功才永久生效（commit），中途出问题一键撤销（rollback）。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["txn", "撤销与提交（rollback/commit）"],
                ],
            },
            {
                "id": "api",
                "name": "好用连接模式与按列名取值",
                "description": "免建文件的纯内存测试库、像字典一样按列名读字段（Row），以及用 `with` 自动提交事务。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["memory", "纯内存临时库（:memory:）"],
                    ["row", "像字典一样按列名取值"],
                    ["ctx", "with 自动提交事务"],
                ],
            },
        ],
        "cases": {
            "aggregate-group-by": {
                "title": "用 GROUP BY 按类别分组汇总（如统计每个品类的总销售额）",
                "goal": "当表里存了很多条零散流水记录，想看“每个分类一共卖了多少钱”时，不需要把全表拉进 Python 自己写循环累加，直接让 SQLite 用 `GROUP BY` 和 `SUM()` 在数据库里一步算好更快更省内存。",
                "result_summary": "按类别聚合后返回 `[('a', 30), ('b', 5)]`，顺序稳定且金额汇总准确。",
                "explain": [
                    {"target": "GROUP BY cat（按类别分桶）", "text": "把所有 `cat` 相同的行归到同一个小组里（比如两条 `'a'` 归一组、一条 `'b'` 归一组），后续聚合函数会针对每个小组分别计算。"},
                    {"target": "SUM(amount)（组内求和）", "text": "算出每个分组的金额总和；同理还可以换成 `COUNT(*)` 算条数、`AVG(amount)` 算均价、`MAX`/`MIN` 算极值。"},
                    {"target": "ORDER BY cat（固定输出顺序）", "text": "SQL 默认不保证分组结果的返回顺序，末尾加上 `ORDER BY` 才能确保每次查询排位稳定。"},
                ],
                "modify": [
                    {"change": "只看总销售额超过 10 元的分类", "how": "在 `GROUP BY cat` 后面加上 `HAVING SUM(amount) > 10`（注意：对聚合结果过滤用 `HAVING`，不是 `WHERE`）。"},
                    {"change": "同时统计每个类别的订单笔数和总金额", "how": "把查询改成 `SELECT cat, COUNT(*), SUM(amount) FROM sales GROUP BY cat ORDER BY cat`。"},
                ],
                "limits": "在标准 SQL 习惯中，`SELECT` 后面出现的非聚合列都应当列在 `GROUP BY` 里；虽然 SQLite 语法较宽松不会立刻报错，但没写进 `GROUP BY` 的列会随机挑一行的值，容易埋坑。",
            },
            "connection-context": {
                "title": "用 with 管理数据库连接：代码块正常结束自动提交事务",
                "goal": "写数据库代码最常忘的一件事就是手动调用 `con.commit()`，或者中途报错忘了 `con.rollback()`。把连接放进 `with con:` 块里，代码块正常跑完会自动提交，一旦中途抛异常会自动回滚。",
                "result_summary": "`with con:` 块内插入的数据被自动提交生效，查询记录数为 1。",
                "explain": [
                    {"target": "with con: 自动管事务（commit / rollback）", "text": "只要 `with` 缩进块里没有抛出异常，退出时会自动执行 `con.commit()`；如果中途报错，则自动执行 `con.rollback()` 撤销半成品改动。"},
                    {"target": "重要易错点：with con 不会自动关闭连接！", "text": "和文件 `with open(...)` 不同，`sqlite3` 的 `with con:` 只负责提交/回滚事务，退出后连接依然开着，所以脚本末尾仍然需要显式调用 `con.close()`。"},
                    {"target": "减少手写 try/except/commit 样板代码", "text": "让关键写入逻辑更干净，尤其适合一次连续改多张表的业务操作。"},
                ],
                "modify": [
                    {"change": "希望退出代码块时顺便自动关闭数据库连接", "how": "使用 `from contextlib import closing`，写成 `with closing(sqlite3.connect('app.db')) as con:`，里面再套 `with con:`。"},
                    {"change": "验证中途报错时真的会自动回滚", "how": "在 `with con:` 里插入一行后故意 `raise RuntimeError('test')`，外面捕获异常再查表，会发现行数仍为 0。"},
                ],
                "limits": "Python 3.12+ 新增了更明确的 `autocommit` 参数；不同版本里 `with con:` 都不等于自动 `close()`，长跑服务忘记关连接仍可能导致文件句柄泄露。",
            },
            "create-table-insert": {
                "title": "从零建一张数据表、写入一条记录并查回来",
                "goal": "Python 标准库自带 `sqlite3`，不用装任何数据库服务器、也不用配密码就能直接用 SQL 存结构化数据。本案例演示最基础的完整闭环：连库 → 建表 → 插入 → 提交 → 查询。",
                "result_summary": "成功建好 `users` 表并插入 `('alice', 1)`，查询读回结果完全一致。",
                "explain": [
                    {"target": "sqlite3.connect(':memory:') 连接数据库", "text": "传入 `':memory:'` 会在内存里建临时库；换成文件路径（如 `'app.db'`）就会自动在硬盘上生成一个可持久保存的单文件数据库。"},
                    {"target": "CREATE TABLE + INSERT", "text": "先定义表名和每一列的名称与类型（`TEXT` 文本、`INT` 整数），再用 `INSERT INTO` 往里写一行数据。"},
                    {"target": "con.commit() 与 fetchone()", "text": "写入改动必须 `commit()` 才会落盘保存；查询时 `.fetchone()` 取出第一条结果（元组形式），没有数据时返回 `None`。"},
                ],
                "modify": [
                    {"change": "把数据持久保存到本地文件，且重复运行建表不报错", "how": "把 `':memory:'` 换成 `'users.db'`，并把建表语句改成 `CREATE TABLE IF NOT EXISTS users(...)`。"},
                    {"change": "表里有多行数据时一次性全部取出来", "how": "把 `.fetchone()` 换成 `.fetchall()`，会返回一个由所有行组成的列表。"},
                ],
                "limits": "SQLite 是动态类型数据库，声明了 `INT` 列其实也能塞进字符串（除非建表末尾加上 `STRICT` 关键字，SQLite 3.37+ 支持）；另外不要把用户输入直接拼接到 `INSERT` SQL 字符串里，应使用参数化占位符。",
            },
            "executemany-bulk": {
                "title": "用 executemany 一次批量插入多行数据（比循环单插快得多）",
                "goal": "需要往数据库里导入几千条 CSV 或接口数据时，如果在 `for` 循环里每插一条就 `commit()` 一次，磁盘会疯狂反复刷写、慢如蜗牛。用 `executemany` 配合单次 `commit()`，能把整批数据在同一个事务里一口气灌进去。",
                "result_summary": "一条 `executemany` 语句批量写入 3 行数据，最终统计总行数为 3。",
                "explain": [
                    {"target": "con.executemany('INSERT INTO t VALUES (?)', rows)", "text": "第一参数是带 `?` 占位符的 SQL 模板，第二参数是参数元组列表（如 `[(0,), (1,), (2,)]`）；数据库只编译一次 SQL 就能复用插入全部行。"},
                    {"target": "注意单元素元组的逗号 (i,)", "text": "Python 里 `(1)` 只是带括号的整数，`[(i,) for i in range(3)]` 里那个逗号才是把它变成单元素元组的关键，漏写会报类型错误。"},
                    {"target": "整批插完再统一 con.commit()", "text": "把所有插入包进同一个事务，只需落盘一次，成千上万行数据的写入速度可以提升几十甚至上百倍。"},
                ],
                "modify": [
                    {"change": "批量插入多列数据（如姓名和年龄）", "how": "写成 `con.executemany('INSERT INTO users VALUES (?, ?)', [('alice', 28), ('bob', 31)])`。"},
                    {"change": "用字典列表直接按字段名批量写入", "how": "把 `?` 换成命名占位符 `:name, :age`，第二参数直接传 `[{'name': 'alice', 'age': 28}, ...]`。"},
                ],
                "limits": "遇到几百万行超大导入时，一次性把整个列表塞进内存可能占内存偏多；此时可以传一个生成器（generator）给 `executemany`，分批 `commit` 既省内存又快。",
            },
            "in-memory-db": {
                "title": "使用 :memory: 纯内存数据库：跑单元测试飞快且零残留文件",
                "goal": "写自动化测试或临时在内存里做几张表的复杂 SQL 关联查询时，专门在硬盘建一个 `.db` 文件既拖慢速度，事后还要清理。连接字符串填 `':memory:'`，SQLite 会在内存里秒建一个干净空库，程序一结束自动消失。",
                "result_summary": "在纯内存数据库里完成建表、写入数字 7 并成功读回，硬盘上不产生任何文件。",
                "explain": [
                    {"target": "sqlite3.connect(':memory:')", "text": "SQLite 约定的特殊名字，不会触发任何磁盘 IO，建表和读写都在内存里瞬间完成，非常适合做单元测试夹具。"},
                    {"target": "进程退出或 close() 后自动清空", "text": "每个测试函数都可以拿到一个 100% 干净的新数据库，彻底杜绝“上一个测试留下的脏数据影响下一个测试”的问题。"},
                    {"target": "与真实文件库 SQL 语法 100% 一致", "text": "平时开发测试用 `:memory:`，上线时只需要把连接路径换成一个真实的 `.db` 文件名，业务 SQL 一行都不用改。"},
                ],
                "modify": [
                    {"change": "把内存数据库里的当前快照导出保存成一个真实硬盘文件", "how": "新建文件连接 `dst = sqlite3.connect('backup.db')`，然后调用 `con.backup(dst)` 即可一键落盘。"},
                    {"change": "需要同一个进程里多个连接共享同一份内存库", "how": "使用 URI 模式：`sqlite3.connect('file:mem1?mode=memory&cache=shared', uri=True)`。"},
                ],
                "limits": "默认情况下，每次调用 `sqlite3.connect(':memory:')` 都会创建彼此完全隔离的独立空库，且一旦调用 `con.close()` 里面的数据就会立刻彻底消失。",
            },
            "join-query": {
                "title": "用 JOIN 把“用户表”和“订单表”拼在一起查询",
                "goal": "在关系型数据库里，用户信息和订单流水通常分表存放（避免每笔订单都重复存一遍用户资料）。想查“每个用户各下了多少钱的订单”，用 `JOIN ... ON` 按用户 ID 把两张表动态连起来即可。",
                "result_summary": "通过内连接匹配 `users.id = orders.uid`，查出 `[('alice', 10)]`。",
                "explain": [
                    {"target": "FROM users u JOIN orders o ON u.id = o.uid", "text": "`u` 和 `o` 是给两张表起的简短别名；`ON u.id = o.uid` 告诉数据库用哪个共同编号把两张表的行对齐拼到一起。"},
                    {"target": "SELECT u.name, o.amount（跨表挑列）", "text": "连好之后，就能在一条结果里同时拿到用户表的姓名和订单表的金额，且加上表别名能避免两张表都有 `id` 列时产生歧义。"},
                    {"target": "con.executescript(...) 一次执行多条 SQL", "text": "初始化测试数据时，用 `executescript` 可以把多条用分号隔开的建表和插入语句一口气跑完（普通 `execute` 一次只能执行一条语句）。"},
                ],
                "modify": [
                    {"change": "把还没下过单的用户也列出来（金额显示为 None）", "how": "把 `JOIN`（默认内连接，只留两边都匹配上的）改成 `LEFT JOIN`（左连接，保留左边所有用户）。"},
                    {"change": "查出每个用户的订单总金额", "how": "在 `JOIN` 后面补上 `GROUP BY u.id, u.name`，把 `o.amount` 改成 `SUM(o.amount)`。"},
                ],
                "limits": "当订单表长到几十万行时，如果 `orders.uid` 列没有建索引（`CREATE INDEX idx_orders_uid ON orders(uid)`），每次 `JOIN` 都要全表扫描会明显变慢。",
            },
            "parameterized-query": {
                "title": "用 ? 占位符做参数化查询，彻底杜绝 SQL 注入风险",
                "goal": "绝对不要用 `f\"SELECT * FROM users WHERE name = '{user_input}'\"` 这种字符串拼接来写 SQL——用户只要名字里带个单引号甚至恶意语句（如 `' OR '1'='1`），轻则程序报错，重则被拖库删表。用 `?` 占位符把值和 SQL 语句分开传，是最基本也最关键的安全习惯。",
                "result_summary": "通过占位符安全传入 `'bob'`，精准命中并返回 `('bob',)`。",
                "explain": [
                    {"target": "WHERE name = ? 与第二参数 ('bob',)", "text": "把 SQL 骨架里的动态值写成 `?`，真实数据作为第二个参数（元组）单独交给数据库驱动去安全绑定，任何特殊字符都会被老老实实当成普通文本，绝不会被当成 SQL 指令执行。"},
                    {"target": "单参数别漏写逗号 ('bob',)", "text": "`execute` 要求参数必须是元组或列表；如果只写 `('bob')`，Python 会把它当成一个普通字符串拆成 3 个字符 `'b','o','b'` 而报错。"},
                    {"target": "既防注入又防单引号语法错误", "text": "哪怕你要查的名字叫 `O'Brien`（自带单引号），参数化查询也能直接正常命中，不用自己操心转义。"},
                ],
                "modify": [
                    {"change": "用命名占位符（:name）代替问号，参数多时更不易错位", "how": "写成 `con.execute('SELECT name FROM users WHERE name = :n', {'n': 'bob'})`。"},
                    {"change": "同时按多个条件筛选", "how": "写成 `WHERE name = ? AND active = ?`，第二参数传 `('bob', 1)`。"},
                ],
                "limits": "`?` 占位符只能用来代替“数据值”，不能用来动态替换表名、列名或 `ORDER BY` 的排序字段；若必须动态选表名/列名，必须先用白名单集合严格校验再拼接。",
            },
            "row-factory-dict": {
                "title": "开启 sqlite3.Row：像字典一样按列名取值（告别易错的 row[0]）",
                "goal": "默认情况下 SQLite 查询返回的是普通元组 `('alice', 28)`，你必须记住 `row[0]` 是名字、`row[1]` 是年龄，以后 SQL 里多查一列，后面的下标全得跟着改。把 `con.row_factory` 设成 `sqlite3.Row`，就能直接写 `row['name']`。",
                "result_summary": "设置 `row_factory = sqlite3.Row` 后，成功通过 `row['name']` 读出 `'alice'`。",
                "explain": [
                    {"target": "con.row_factory = sqlite3.Row（全局生效）", "text": "在连接对象上设置一次，之后这条连接查出来的每一行都会自动包装成 `Row` 对象，不用每次查询单独转换。"},
                    {"target": "既支持 row['name'] 也兼容 row[0]", "text": "`sqlite3.Row` 非常省心：按列名访问可读性极高，同时还保留了按数字下标访问的能力，迁移老代码无痛。"},
                    {"target": "dict(row) 一键转标准字典", "text": "如果要把查询结果直接拿去 `json.dumps` 返回给前端，套一层 `dict(row)` 就能变成真正的 Python `dict`。"},
                ],
                "modify": [
                    {"change": "把整批查询结果直接转成字典列表准备导出 JSON", "how": "写成 `[dict(r) for r in con.execute('SELECT * FROM users').fetchall()]`。"},
                    {"change": "查看当前行包含哪些列名", "how": "调用 `row.keys()` 即可拿到所有列名列表。"},
                ],
                "limits": "`sqlite3.Row` 是只读对象，不能直接做 `row['name'] = 'new'` 修改，也不能直接被 `json.dumps` 序列化（需要先 `dict(row)` 转换一下）。",
            },
            "transaction-rollback": {
                "title": "用事务 rollback 撤销未提交写入：半路出错能一键恢复原状",
                "goal": "像“A 账户扣钱 + B 账户加钱”这种关联操作，绝不能只成功一半。数据库“事务”会把多步写入暂存在草稿区：中途发现不对劲就调 `rollback()` 一键作废，全部确认无误再调 `commit()` 正式生效。",
                "result_summary": "第一次插入后执行 `rollback()`，表行数归零（`after_rollback=0`）；第二次插入并 `commit()` 后才永久生效（`after_commit=1`）。",
                "explain": [
                    {"target": "未 commit 前的写入都在“草稿事务”里", "text": "SQLite 默认会在你执行第一条写入语句时自动开启事务，在 `commit()` 之前这些改动并没有真正落盘定案。"},
                    {"target": "con.rollback() 一键回退", "text": "把当前未提交事务里的所有插入、更新、删除全部撤销，让数据库回到上次提交后的干净状态。"},
                    {"target": "con.commit() 正式确认生效", "text": "把当前事务里的改动永久写入数据库；提交之后其他连接就能看到最新数据，也无法再通过 `rollback()` 撤销。"},
                ],
                "modify": [
                    {"change": "把多步关联写入包在 try/except 里自动兜底", "how": "在 `try` 末尾写 `con.commit()`，在 `except Exception:` 里写 `con.rollback(); raise`（或者直接用更简洁的 `with con:`）。"},
                    {"change": "需要更严格的并发锁控制时显式声明事务起点", "how": "先执行 `con.execute('BEGIN IMMEDIATE')` 提前锁住写权限，减少多线程同时写入时的锁冲突。"},
                ],
                "limits": "在 Python 旧版 `sqlite3` 默认设置下，执行建表/改表等结构语句（DDL）前可能会隐式提交之前未提交的事务；高并发多进程同时高频写入同一 `.db` 文件时容易遇到 `database is locked`，可开启 WAL 模式（`PRAGMA journal_mode=WAL`）缓解。",
            },
        },
    },
    "content-collab/openpyxl": {
        "taxonomy": [
            {
                "id": "workbook",
                "name": "新建、保存与读取 Excel 文件",
                "description": "不装 Microsoft Excel 也能用纯 Python 创建 `.xlsx` 工作簿、写入单元格数据，以及打开已有表格读取数值。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["create", "新建并保存表格"],
                    ["read", "打开并读取单元格"],
                ],
            },
            {
                "id": "style-format",
                "name": "表头美化与单元格合并",
                "description": "给表头加粗、改字号、填背景底色，以及合并跨列大标题，让自动生成的报表更好看。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["style", "字体与背景填充"],
                    ["merge", "合并单元格写标题"],
                ],
            },
            {
                "id": "structure",
                "name": "多工作表、冻结表头与调行列宽",
                "description": "一个文件里放多张 Sheet 并跨表引用、冻结首行方便滚动浏览，以及拉宽列宽防止文字被截断。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["sheets", "多工作表管理"],
                    ["freeze", "冻结首行表头"],
                    ["dims", "调整行高与列宽"],
                ],
            },
            {
                "id": "formula-chart",
                "name": "写入 Excel 公式与自动插图",
                "description": "把会随数据自动重算的原生公式和可视化柱状图直接写进 `.xlsx` 文件。",
                "color": "rose",
                "kind": "outcome",
                "groups": [
                    ["formula", "写入原生公式"],
                    ["chart", "自动插入柱状图"],
                ],
            },
        ],
        "cases": {
            "add-bar-chart": {
                "title": "根据表格数据自动在 Excel 里插入一张原生柱状图",
                "goal": "每周导完销售数据还要手动在 Excel 里框选区域插图表非常耗时。本案例用 `openpyxl` 的 `BarChart` 和 `Reference` 指定好数据区和横轴分类，保存后打开文件就能直接看到可交互编辑的原生 Excel 柱状图。",
                "result_summary": "写入 Q1–Q3 销量数据并在 `E2` 位置插入标题为“销量”的柱状图，重新打开确认图表对象已保存。",
                "explain": [
                    {"target": "Reference(ws, min_col=2, min_row=1, max_row=4)", "text": "用行列号精确框出图表的数据区域：第 2 列第 1–4 行包含表头“销量”和三个季度数值，配合 `titles_from_data=True` 自动把第 1 行当图例标题。"},
                    {"target": "chart.set_categories(cats)", "text": "把第 1 列第 2–4 行（Q1、Q2、Q3，不含表头）设为横坐标分类标签，让每根柱子都有清晰名字。"},
                    {"target": "ws.add_chart(chart, 'E2')", "text": "把图表左上角锚定在 `E2` 单元格旁边，避免遮挡左侧原始数据表。"},
                ],
                "modify": [
                    {"change": "把竖直柱状图改成折线图或饼图", "how": "从 `openpyxl.chart` 改导 `LineChart` 或 `PieChart`，其余框选 `Reference` 的写法几乎一致。"},
                    {"change": "调大图表尺寸或给纵轴加上单位标题", "how": "设置 `chart.width = 16`、`chart.height = 10`，并设置 `chart.y_axis.title = '件数'`。"},
                ],
                "limits": "`openpyxl` 写入的是原生图表定义，最终配色、字体渲染和细节样式由打开文件的软件（Excel、WPS、Numbers 或 LibreOffice）决定，在不同软件里观感可能略有差异。",
            },
            "apply-cell-styles": {
                "title": "给表头设置加粗大字号和浅蓝背景底色",
                "goal": "程序默认生成的 Excel 表格全是素白黑字，表头和正文混在一起不好看。用 `Font` 和 `PatternFill` 就能给表头加上加粗字体和柔和底色，一眼区分结构。",
                "result_summary": "把 `A1` 单元格设成 14 号加粗字体与浅蓝底色（`D9E8FB`），保存并重新读取确认加粗样式生效。",
                "explain": [
                    {"target": "Font(bold=True, size=14)", "text": "控制字体样式：这里开启加粗并放大到 14 号字，还可以继续传 `name='微软雅黑'` 或 `color='FFFFFF'` 改字体与文字颜色。"},
                    {"target": "PatternFill('solid', fgColor='D9E8FB')", "text": "给单元格涂上纯色背景填充；注意在 `openpyxl` 里，纯色填充（`'solid'`）的背景色要传给 `fgColor`（6 位十六进制色值，不带 `#` 号）。"},
                    {"target": "样式对象不可原地改属性", "text": "`openpyxl` 的样式对象是不可变的，修改时要构造新的 `Font(...)` 赋给 `cell.font`，好在同一个 `Font` 对象可以安全复用到整行表头单元格。"},
                ],
                "modify": [
                    {"change": "一次性把整行表头（第 1 行全部单元格）都加上统一样式", "how": "写循环 `for cell in ws[1]: cell.font = header_font; cell.fill = header_fill`。"},
                    {"change": "给金额列加上千分位和两位小数格式", "how": "设置单元格的 `cell.number_format = '#,##0.00'`，数值仍是数字（可参与求和），但显示更规范。"},
                ],
                "limits": "尽量使用明确的 6 位十六进制 RGB 色值（如 `D9E8FB`），不要依赖 Excel 主题色索引，因为不同用户的 Office 主题配色方案不同会导致变色。",
            },
            "create-workbook": {
                "title": "从零新建一个 Excel 工作簿（.xlsx），写入单元格并保存",
                "goal": "不需要电脑装 Microsoft Excel，就能用 Python 自动产出标准的 `.xlsx` 表格文件。本案例演示最精简的 4 步骨架：建工作簿 → 取当前表 → 写单元格 → 保存到硬盘。",
                "result_summary": "成功生成 `fixtures/created.xlsx`，重新打开读回 `A1` 单元格值为 `'hello'`。",
                "explain": [
                    {"target": "wb = Workbook(); ws = wb.active", "text": "新建的工作簿会自动带一张默认空白工作表，通过 `wb.active` 拿到它就能立刻往里写内容。"},
                    {"target": "ws['A1'] = 'hello'（按 Excel 坐标写入）", "text": "直接用大家最熟悉的 `A1`、`B2` 坐标就能赋值；如果要按数字行列循环写，也可以用 `ws.cell(row=1, column=1, value='hello')`（注意从 1 开始，不是 0）。"},
                    {"target": "wb.save(OUT) 真正落盘", "text": "所有改动在调用 `wb.save(...)` 之前都只在内存里；保存前先 `OUT.parent.mkdir(...)` 确保目录存在。"},
                ],
                "modify": [
                    {"change": "一整行一整行批量追加数据（适合导出列表）", "how": "直接调用 `ws.append(['姓名', '分数'])` 和 `ws.append(['小明', 95])`，会自动顺着往下找空白行写入。"},
                    {"change": "把默认工作表名 `Sheet` 改成有意义的中文名", "how": "加一句 `ws.title = '销售明细'`。"},
                ],
                "limits": "`openpyxl` 只支持现代 `.xlsx` / `.xlsm` 格式，不支持老旧的 Excel 97–2003 `.xls` 格式（读取 `.xls` 需改用 `xlrd` 或先转换格式）。",
            },
            "freeze-panes": {
                "title": "冻结首行表头（freeze_panes='A2'），往下翻几百行表头依然固定",
                "goal": "导出的报表一旦超过一屏，用户往下滚动查看数据时，最上面那行表头就会滚出视野，根本分不清每一列是啥。在生成文件时顺手设一句 `ws.freeze_panes = 'A2'`，打开就能直接享受“表头锁定”体验。",
                "result_summary": "写入 29 行数据并设置首行冻结，重新打开验证 `freeze_panes` 属性为 `'A2'`。",
                "explain": [
                    {"target": "为什么冻结第 1 行要写 'A2' 而不是 'A1'", "text": "`freeze_panes` 指定的单元格代表“冻结线右下角的第一个可滚动格子”——它**上方**的所有行和**左侧**的所有列都会被冻住，所以写 `A2` 正好只冻结第 1 行。"},
                    {"target": "同时冻结首行和首列怎么写", "text": "同理，把坐标设为 `'B2'`，就能把第 1 行（上方）和 A 列（左侧）同时锁死，非常适合宽表。"},
                    {"target": "取消冻结只需设为 None", "text": "如果模板文件原来有冻结想去掉，赋值为 `ws.freeze_panes = None` 即可。"},
                ],
                "modify": [
                    {"change": "表头占了前两行（比如第 1 行大标题 + 第 2 行列名）", "how": "把 `ws.freeze_panes` 改成 `'A3'`，一次性冻结前两行。"},
                    {"change": "顺手给首行表头加上自动筛选下拉箭头", "how": "补一句 `ws.auto_filter.ref = ws.dimensions`，用户打开就能直接按列筛选排序。"},
                ],
                "limits": "`freeze_panes` 只是保存在 `.xlsx` 里的视图显示指令，不会影响数据读取或公式计算，具体效果需在 Excel / WPS / LibreOffice 中打开查看。",
            },
            "merge-cells": {
                "title": "合并多个单元格做跨列大标题（merge_cells）",
                "goal": "制作正式报表或财务汇总表时，顶部往往需要一个横跨整张表宽度的居中大标题。本案例用 `merge_cells('A1:C1')` 把三个格子合成一个，并在左上角写入标题文字。",
                "result_summary": "成功合并 `A1:C1` 区域并写入“跨列标题”，重新打开验证合并区域列表中包含 `A1:C1`。",
                "explain": [
                    {"target": "ws.merge_cells('A1:C1')", "text": "把从 `A1` 到 `C1` 的连续矩形区域合并成一个大单元格；也支持用数字行列范围调用 `merge_cells(start_row=1, start_column=1, end_row=1, end_column=3)`。"},
                    {"target": "值必须写在合并区域的左上角（A1）", "text": "合并后，区域内除左上角外的其他格子（`B1`、`C1`）都会变成只读的 `MergedCell` 占位符，尝试给 `ws['B1']` 赋值会直接报错。"},
                    {"target": "合并后通常配合居中对齐更好看", "text": "文字默认靠左显示，实际做报表时常再给 `A1` 配上水平居中对齐。"},
                ],
                "modify": [
                    {"change": "让跨列标题水平和垂直都居中显示", "how": "导入 `from openpyxl.styles import Alignment`，再加一句 `ws['A1'].alignment = Alignment(horizontal='center', vertical='center')`。"},
                    {"change": "取消已有表格里的单元格合并", "how": "调用 `ws.unmerge_cells('A1:C1')` 即可恢复成 3 个独立格子。"},
                ],
                "limits": "如果合并前 `B1`、`C1` 里原本就有数据，合并后只保留左上角 `A1` 的值，其余格子的旧数据会丢失；此外带合并单元格的表格后续做程序读取或数据透视表会更麻烦，建议仅用于展示型报表标题。",
            },
            "multi-worksheets": {
                "title": "在一个 Excel 里创建多张工作表（Sheet），并用公式跨表引用",
                "goal": "真实业务报表通常需要把“原始明细”和“汇总看板”分在不同的工作表里，既清爽又方便汇总。本案例演示重命名默认表、新建第二张表，并在“汇总”表里直接引用“数据”表的单元格。",
                "result_summary": "生成包含 `['数据', '汇总']` 两张工作表的文件，且“汇总”表 `A1` 写入跨表引用公式 `=数据!A1`。",
                "explain": [
                    {"target": "wb.active.title = '数据' 与 wb.create_sheet('汇总')", "text": "先把自带的默认表改名为“数据”，再用 `create_sheet` 追加一张新表“汇总”（默认插在最后，也可传第二个位置参数如 `0` 插到最前面）。"},
                    {"target": "wb['数据']['A1'] 按表名精准切换", "text": "用字典下标 `wb['工作表名']` 随时拿到任意一张表，避免靠 `wb.active` 切换不清把数据写错表。"},
                    {"target": "'=数据!A1' 跨表公式语法", "text": "Excel 里用 `表名!单元格` 引用另一张表的格子；如果表名包含空格或特殊符号，需要用单引号括起来写成 `='2026 数据'!A1`。"},
                ],
                "modify": [
                    {"change": "把新建的“汇总”表放到最前面当第一页", "how": "调用 `wb.create_sheet('汇总', 0)`，索引 `0` 表示插在最左侧。"},
                    {"change": "删除工作簿里不需要的某张旧表", "how": "调用 `wb.remove(wb['旧表名'])` 或 `del wb['旧表名']`。"},
                ],
                "limits": "Excel 规定工作表名称不能超过 31 个字符，且不能包含 `\\ / ? * [ ] :` 这些非法符号；如果工作簿里只剩最后一张表，不能把它全部删光。",
            },
            "read-cells": {
                "title": "打开已有 .xlsx 文件，按坐标读取指定单元格里的内容",
                "goal": "做自动化核对或数据导入时，经常要打开别人发来的 Excel 文件取出特定格子的值（比如总金额、版本号或配置参数）。本案例演示用 `load_workbook` 打开文件并精准读取 `A1` 和 `B2`。",
                "result_summary": "成功打开 `fixtures/sample.xlsx`，准确读出 `A1='alpha'` 和 `B2=42`。",
                "explain": [
                    {"target": "load_workbook(SRC).active", "text": "`load_workbook` 负责把磁盘上的 `.xlsx` 加载到内存，`.active` 取当前激活的那张工作表；如果文件有多张表，更稳妥的写法是按名字取 `wb['表名']`。"},
                    {"target": "别忘了末尾的 .value", "text": "`ws['A1']` 拿到的是单元格对象（包含字体、边框、坐标等一堆信息），真正里面的文字或数字要通过 `.value` 才能取出来。"},
                    {"target": "自动还原基础数据类型", "text": "写入时的字符串、整数、浮点数、日期等，读回来时 `openpyxl` 会自动还原成对应的 Python 类型（例如 `B2` 读出来直接是整数 `42` 而非字符串 `'42'`）。"},
                ],
                "modify": [
                    {"change": "一次性把整张表按行全部读成纯值元组", "how": "用 `for row in ws.iter_rows(values_only=True): print(row)`，省去一个个写 `.value` 的麻烦。"},
                    {"change": "读取包含公式的表格时，想直接拿到算好的结果而不是公式字符串", "how": "打开时传 `load_workbook(SRC, data_only=True)`（前提是该文件曾被 Excel 保存过缓存结果）。"},
                ],
                "limits": "如果 `.xlsx` 文件特别大（几万行以上），默认模式会把全部样式和对象一次性加载进内存，非常慢且费内存；此时请改用只读流式模式 `load_workbook(SRC, read_only=True)`。",
            },
            "row-col-dimensions": {
                "title": "手动调高行高、拉宽列宽，解决表格文字被截断或显示成 ###",
                "goal": "用程序生成的 Excel 一打开，长文字和日期经常挤在默认窄列里被截断，甚至数字直接变成 `###`。通过设置 `row_dimensions` 和 `column_dimensions`，能让报表一打开就舒展整齐。",
                "result_summary": "成功把第 1 行高度设为 22、A 列宽度设为 18，保存后重新读取核对无误。",
                "explain": [
                    {"target": "ws.row_dimensions[1].height = 22", "text": "行高用数字行号索引（从 1 开始），单位是磅（pt，与字号单位一致），把表头行调高到 22–28 视觉上会舒服很多。"},
                    {"target": "ws.column_dimensions['A'].width = 18", "text": "列宽用列字母索引（如 `'A'`、`'B'`），单位近似于默认字体下能放下的英文字符个数；中文字符通常占 2 个英文宽度，所以放中文列宽要多留余量。"},
                    {"target": "可与自动换行配合使用", "text": "遇到很长的备注文字，调宽列宽后再配合 `Alignment(wrap_text=True)` 开启自动换行，就能彻底告别文字溢出。"},
                ],
                "modify": [
                    {"change": "按每列最长内容自动估算并批量设置列宽", "how": "遍历每一列单元格，算出最大字符宽度（中文按 2 算、英文按 1 算）再加 4 的留白，赋给 `ws.column_dimensions[col_letter].width`。"},
                    {"change": "批量给第 2 行到第 20 行统一设行高", "how": "写循环 `for r in range(2, 21): ws.row_dimensions[r].height = 20`。"},
                ],
                "limits": "Excel 的列宽单位并不是精确像素，不同操作系统（macOS vs Windows）和不同默认字体下实际显示宽度会有轻微偏差，建议在估算值上多加 2–4 个字符的缓冲余量。",
            },
            "write-formula": {
                "title": "往单元格里写入会动态重算的原生 Excel 公式（如 =A1+B1）",
                "goal": "如果只把 Python 算好的死数字填进报表，别人拿到 Excel 改了一个数，合计数不会跟着变。直接把以 `=` 开头的公式字符串写进单元格，别人打开表格修改任意源数据时，结果都会自动联动重算。",
                "result_summary": "在 `A1`、`B1` 写入 3 和 5，在 `C1` 写入公式 `=A1+B1`，重新打开确认公式字符串完整保留。",
                "explain": [
                    {"target": "ws['C1'] = '=A1+B1'（以等号开头即公式）", "text": "只要字符串以 `=` 开头，`openpyxl` 就会把它识别为原生 Excel 公式存进去，支持 `SUM`、`AVERAGE`、`IF`、`VLOOKUP` 等所有标准英文函数名。"},
                    {"target": "默认读回的是公式文本本身", "text": "`load_workbook(OUT)` 默认 `data_only=False`，所以读回 `C1.value` 拿到的是 `'=A1+B1'`，适合二次编辑表格时保留公式不被死数字覆盖。"},
                    {"target": "关键提醒：openpyxl 不会替你算出公式结果", "text": "`openpyxl` 只负责写文件，内部没有 Excel 计算引擎；用它刚写完公式保存后，如果立刻用 `data_only=True` 去读 `C1`，拿到的是 `None`，必须由 Excel 或 LibreOffice 打开并保存一次才会生成缓存计算值。"},
                ],
                "modify": [
                    {"change": "对一整列（比如 A2 到 A100）自动求和", "how": "写入 `ws['A101'] = '=SUM(A2:A100)'`（注意函数名必须用英文大写，不要写中文函数名）。"},
                    {"change": "在服务器或脚本里把公式真正算出结果并缓存进文件", "how": "调用命令行 LibreOffice 无头转换（如 `soffice --headless --convert-to xlsx`）触发重算，再读取缓存值。"},
                ],
                "limits": "`openpyxl` 不内置公式计算引擎，无法直接校验公式语法错误，也不会生成缓存结果；另外新版 Excel 动态数组函数（如 `XLOOKUP`、`FILTER`）在写入时有时需要加 `_xlfn.` 前缀才能兼容。",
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

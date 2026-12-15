#!/usr/bin/env python3
"""Generate Operation Gallery content for info-knowledge packages."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-15"
VERIFY_SCRIPT = textwrap.dedent(
    '''\
    #!/usr/bin/env python3
    """逐个运行 examples/*.py，要求退出码 0 且最后一行为 PASS；结果写入 reports/verify_run.json。"""
    from __future__ import annotations

    import json
    import subprocess
    import sys
    import time
    from pathlib import Path

    ROOT = Path(__file__).resolve().parents[1]


    def main() -> int:
        results = []
        for path in sorted((ROOT / "examples").glob("*.py")):
            t0 = time.monotonic()
            proc = subprocess.run(
                [sys.executable, str(path)],
                capture_output=True,
                text=True,
                timeout=90,
                cwd=str(ROOT),
            )
            lines = proc.stdout.strip().splitlines()
            ok = proc.returncode == 0 and bool(lines) and lines[-1] == "PASS"
            results.append(
                {
                    "example": path.name,
                    "ok": ok,
                    "returncode": proc.returncode,
                    "seconds": round(time.monotonic() - t0, 2),
                    "stderr_tail": proc.stderr.strip().splitlines()[-3:] if proc.stderr.strip() else [],
                }
            )
            print(f"{'OK  ' if ok else 'FAIL'} {path.name} ({results[-1]['seconds']}s)")
            if not ok:
                if proc.stdout.strip():
                    print("STDOUT:", proc.stdout.strip()[-500:])
                if proc.stderr.strip():
                    print("STDERR:", proc.stderr.strip()[-500:])
        report = {
            "python": sys.version.split()[0],
            "passed": sum(r["ok"] for r in results),
            "total": len(results),
            "results": results,
        }
        (ROOT / "reports").mkdir(exist_ok=True)
        (ROOT / "reports" / "verify_run.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8"
        )
        print(f"{report['passed']}/{report['total']} passed (python {report['python']})")
        return 0 if report["passed"] == report["total"] else 1


    if __name__ == "__main__":
        raise SystemExit(main())
    '''
)

BUILD_PATCH_FORMAL = '''
        "formal": sum(1 for c in cases if c["verification_status"] == "formal"),
'''


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not text.endswith("\n"):
        text += "\n"
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, obj) -> None:
    write(path, json.dumps(obj, ensure_ascii=False, indent=2))


def case(
    *,
    id: str,
    domain: str,
    group: str,
    level: str,
    title: str,
    goal: str,
    summary: str,
    sample: str,
    install: list[str],
    run: str,
    explain: list[dict],
    modify: list[dict],
    limits: str,
    refs: list[str],
    tags: list[str],
    related: list[str],
    verification: dict,
    packages: list[str] | None = None,
    files: list[str] | None = None,
    input_text: str = "无外部输入；数据在脚本内构造。",
    python: str = ">=3.10",
) -> dict:
    return {
        "id": id,
        "domain": domain,
        "group": group,
        "level": level,
        "title": title,
        "goal": goal,
        "result": {"summary": summary, "sample": sample},
        "setup": {
            "python": python,
            "install": install,
            "env": [],
            "files": files or [],
        },
        "packages": packages or [],
        "run": run,
        "input": input_text,
        "explain": explain,
        "modify": modify,
        "limits": limits,
        "refs": refs,
        "tags": tags,
        "kind": "官方能力",
        "verification": verification,
        "related": related,
    }


def patch_build_content(pkg_dir: Path) -> None:
    path = pkg_dir / "scripts" / "build_content.py"
    text = path.read_text(encoding="utf-8")
    if '"formal"' not in text:
        text = text.replace(
            '        "partial": sum(1 for c in cases if c["verification_status"] == "partial"),\n',
            '        "partial": sum(1 for c in cases if c["verification_status"] == "partial"),\n'
            '        "formal": sum(1 for c in cases if c["verification_status"] == "formal"),\n'
            '        "analysis": sum(1 for c in cases if c["verification_status"] == "analysis"),\n',
        )
        path.write_text(text, encoding="utf-8")
    write(pkg_dir / "scripts" / "verify_examples.py", VERIFY_SCRIPT)


def emit_package(
    name: str,
    *,
    meta: dict,
    taxonomy: list,
    versions: dict,
    refs: dict,
    requirements: str,
    research_tasks: str,
    research_sources: str,
    readme: str,
    cases: list[tuple[dict, str]],
) -> None:
    pkg = ROOT / name
    patch_build_content(pkg)
    write_json(pkg / "content" / "meta.json", meta)
    write_json(pkg / "content" / "taxonomy.json", taxonomy)
    write_json(pkg / "content" / "versions.json", versions)
    write_json(pkg / "content" / "refs.json", refs)
    write(pkg / "requirements.txt", requirements)
    write(pkg / "research" / "TASKS.md", research_tasks)
    write(pkg / "research" / "SOURCES.md", research_sources)
    write(pkg / "README.md", readme)
    cases_dir = pkg / "content" / "cases"
    if cases_dir.exists():
        for old in cases_dir.glob("*.json"):
            old.unlink()
    examples_dir = pkg / "examples"
    examples_dir.mkdir(exist_ok=True)
    for old in examples_dir.glob("*.py"):
        old.unlink()
    for c, code in cases:
        write_json(cases_dir / f"{c['id']}.json", c)
        write(examples_dir / f"{c['id'].replace('-', '_')}.py", code)


def local_v(note: str | None = None) -> dict:
    return {
        "status": "local",
        "note": note or f"{DATE} 实跑退出码 0；本地通过（见 reports/VERIFY.md）",
    }


def formal_v(note: str) -> dict:
    return {"status": "formal", "note": note}


# ---------------------------------------------------------------------------
# beautifulsoup4
# ---------------------------------------------------------------------------

BS4_INSTALL = ["pip install beautifulsoup4 lxml"]


def build_bs4() -> None:
    cases = []

    cases.append(
        (
            case(
                id="parse-html-basic",
                domain="parse",
                group="html",
                level="basic",
                title="用 html.parser 解析 HTML 并取标题",
                goal="把一段 HTML 字符串解析成 BeautifulSoup，读取 title 与正文文本。",
                summary="成功解析并打印 title 与 p 文本。",
                sample="title=示例页\nbody=你好，世界\nPASS",
                install=BS4_INSTALL,
                run="python examples/parse_html_basic.py",
                explain=[
                    {"target": "BeautifulSoup(markup, 'html.parser')", "text": "内置解析器，无需额外 C 依赖即可解析 HTML。"},
                    {"target": "soup.title.string", "text": "取 <title> 节点的文本内容。"},
                ],
                modify=[{"change": "换成 'lxml'", "how": "安装 lxml 后通常更快，容错策略略有不同。"}],
                limits="畸形 HTML 在不同 parser 下树结构可能不同。",
                refs=["bs4-docs"],
                tags=["BeautifulSoup", "html.parser"],
                related=["css-select-find"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """用 html.parser 解析 HTML。"""
                from bs4 import BeautifulSoup

                HTML = """<!doctype html>
                <html><head><title>示例页</title></head>
                <body><p>你好，世界</p></body></html>"""


                def main() -> None:
                    soup = BeautifulSoup(HTML, "html.parser")
                    title = soup.title.string if soup.title else None
                    body = soup.find("p").get_text()
                    print(f"title={title}")
                    print(f"body={body}")
                    assert title == "示例页" and body == "你好，世界"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="css-select-find",
                domain="select",
                group="css",
                level="basic",
                title="用 CSS 选择器选取卡片标题",
                goal="对列表页 HTML 使用 select/select_one 抓取 .card h2 文本。",
                summary="选中两张卡片标题。",
                sample="titles=['Alpha', 'Beta']\nPASS",
                install=BS4_INSTALL,
                run="python examples/css_select_find.py",
                explain=[
                    {"target": "soup.select('.card h2')", "text": "返回匹配节点列表（SoupSieve）。"},
                    {"target": "select_one", "text": "只取第一个匹配，无则 None。"},
                ],
                modify=[{"change": "过滤 data-id", "how": "用 '[data-id=\"2\"] h2' 精确定位。"}],
                limits="CSS 选择器能力取决于 soupsieve 版本。",
                refs=["bs4-css"],
                tags=["select", "CSS"],
                related=["extract-links-attrs"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """CSS 选择器选取节点。"""
                from bs4 import BeautifulSoup

                HTML = """
                <ul>
                  <li class="card" data-id="1"><h2>Alpha</h2></li>
                  <li class="card" data-id="2"><h2>Beta</h2></li>
                </ul>
                """


                def main() -> None:
                    soup = BeautifulSoup(HTML, "html.parser")
                    titles = [n.get_text(strip=True) for n in soup.select(".card h2")]
                    first = soup.select_one(".card h2").get_text(strip=True)
                    print(f"titles={titles}")
                    assert titles == ["Alpha", "Beta"] and first == "Alpha"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="navigate-tree",
                domain="navigate",
                group="tree",
                level="basic",
                title="父子与兄弟节点导航",
                goal="从某个 <li> 出发找到父 ul、下一个兄弟与全部子节点文本。",
                summary="打印 parent/next_sibling/children。",
                sample="parent=ul\nnext=B\nchildren=['A']\nPASS",
                install=BS4_INSTALL,
                run="python examples/navigate_tree.py",
                explain=[
                    {"target": "tag.parent", "text": "向上到直接父节点。"},
                    {"target": "find_next_sibling", "text": "跳过空白 NavigableString，取下一标签兄弟。"},
                ],
                modify=[{"change": "用 .parents", "how": "向上迭代全部祖先。"}],
                limits="直接 .next_sibling 常碰到空白文本节点。",
                refs=["bs4-docs"],
                tags=["parent", "sibling"],
                related=["parse-html-basic"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """树导航：parent / sibling / children。"""
                from bs4 import BeautifulSoup

                HTML = "<ul><li>A</li><li>B</li></ul>"


                def main() -> None:
                    soup = BeautifulSoup(HTML, "html.parser")
                    a = soup.find("li", string="A")
                    parent_name = a.parent.name
                    nxt = a.find_next_sibling("li").get_text(strip=True)
                    children = [c.get_text(strip=True) for c in a.parent.find_all("li", recursive=False)][:1]
                    print(f"parent={parent_name}")
                    print(f"next={nxt}")
                    print(f"children={children}")
                    assert parent_name == "ul" and nxt == "B" and children == ["A"]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="extract-links-attrs",
                domain="extract",
                group="attrs",
                level="basic",
                title="提取全部 a[href] 链接与属性",
                goal="遍历页面中的 <a>，收集绝对/相对 href 与 link text。",
                summary="得到两条链接记录。",
                sample="links=[{'text': '文档', 'href': '/docs'}, {'text': '外链', 'href': 'https://example.com'}]\nPASS",
                install=BS4_INSTALL,
                run="python examples/extract_links_attrs.py",
                explain=[
                    {"target": "tag.get('href')", "text": "安全读取属性，缺失时返回 None。"},
                    {"target": "find_all('a', href=True)", "text": "只取带 href 的锚点。"},
                ],
                modify=[{"change": "过滤外链", "how": "用 href.startswith('http') 判断。"}],
                limits="相对路径需自行用 urljoin 拼接基址。",
                refs=["bs4-docs"],
                tags=["href", "attrs"],
                related=["css-select-find"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """提取 a[href]。"""
                from bs4 import BeautifulSoup

                HTML = '<p><a href="/docs">文档</a> <a href="https://example.com">外链</a></p>'


                def main() -> None:
                    soup = BeautifulSoup(HTML, "html.parser")
                    links = [
                        {"text": a.get_text(strip=True), "href": a.get("href")}
                        for a in soup.find_all("a", href=True)
                    ]
                    print(f"links={links}")
                    assert links == [
                        {"text": "文档", "href": "/docs"},
                        {"text": "外链", "href": "https://example.com"},
                    ]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="modify-decompose",
                domain="modify",
                group="edit",
                level="intermediate",
                title="删除广告节点并改写正文",
                goal="decompose 广告 div，再把正文 p 文本改成新内容后输出。",
                summary="广告移除、正文已改写。",
                sample="clean=<div id=\"main\"><p>已清洗</p></div>\nPASS",
                install=BS4_INSTALL,
                run="python examples/modify_decompose.py",
                explain=[
                    {"target": "tag.decompose()", "text": "从树中彻底删除节点及其内容。"},
                    {"target": "tag.string = ...", "text": "替换标签的文本子节点。"},
                ],
                modify=[{"change": "用 extract()", "how": "返回被移除子树，可继续使用。"}],
                limits="改写后若需保留子标签，应改用 clear+append 而不是赋值 string。",
                refs=["bs4-docs"],
                tags=["decompose", "modify"],
                related=["prettify-output"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """删除节点并改写文本。"""
                from bs4 import BeautifulSoup

                HTML = '<div id="main"><div class="ad">广告</div><p>原文</p></div>'


                def main() -> None:
                    soup = BeautifulSoup(HTML, "html.parser")
                    for ad in soup.select("div.ad"):
                        ad.decompose()
                    soup.find("p").string = "已清洗"
                    clean = str(soup.find(id="main"))
                    print(f"clean={clean}")
                    assert "广告" not in clean and "已清洗" in clean
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="parse-xml-lxml",
                domain="parse",
                group="xml",
                level="intermediate",
                title="用 lxml-xml 解析 XML 命名空间节点",
                goal="解析带默认命名空间的 XML，按本地名找到 item 文本。",
                summary="读出两个 item。",
                sample="items=['一', '二']\nPASS",
                install=BS4_INSTALL,
                run="python examples/parse_xml_lxml.py",
                explain=[
                    {"target": "features='xml' / 'lxml-xml'", "text": "按 XML 规则解析（区分大小写、自闭合等）。"},
                    {"target": "item.get('id')", "text": "读取元素属性。"},
                ],
                modify=[{"change": "保留命名空间", "how": "用 soup.find('ns:item') 或 attrs 按 Clark 记法匹配。"}],
                limits="html.parser 不适合严格 XML；需安装 lxml。",
                refs=["bs4-docs"],
                tags=["xml", "lxml"],
                related=["parse-html-basic"],
                verification=local_v(),
                packages=["beautifulsoup4", "lxml"],
            ),
            textwrap.dedent(
                '''\
                """用 lxml-xml 解析 XML。"""
                from bs4 import BeautifulSoup

                XML = """<?xml version="1.0"?>
                <root>
                  <item id="1">一</item>
                  <item id="2">二</item>
                </root>
                """


                def main() -> None:
                    soup = BeautifulSoup(XML, "lxml-xml")
                    items = [n.get_text(strip=True) for n in soup.find_all("item")]
                    print(f"items={items}")
                    assert items == ["一", "二"]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="prettify-output",
                domain="output",
                group="format",
                level="basic",
                title="prettify 美化并编码输出 HTML",
                goal="解析压缩 HTML，用 prettify 生成缩进文本并检查编码声明。",
                summary="输出含缩进的多行 HTML。",
                sample="lines>=3\nhas_div=True\nPASS",
                install=BS4_INSTALL,
                run="python examples/prettify_output.py",
                explain=[
                    {"target": "soup.prettify()", "text": "生成缩进后的 Unicode 字符串。"},
                    {"target": "encode(formatter=...)", "text": "可控制实体编码策略。"},
                ],
                modify=[{"change": "formatter='minimal'", "how": "减少实体转义。"}],
                limits="prettify 会插入空白，可能影响依赖空白的内联布局。",
                refs=["bs4-docs"],
                tags=["prettify"],
                related=["modify-decompose"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """prettify 美化输出。"""
                from bs4 import BeautifulSoup

                HTML = "<div><p>x</p><p>y</p></div>"


                def main() -> None:
                    soup = BeautifulSoup(HTML, "html.parser")
                    pretty = soup.prettify()
                    lines = [ln for ln in pretty.splitlines() if ln.strip()]
                    print(f"lines={len(lines)}")
                    print(f"has_div={'<div>' in pretty}")
                    assert len(lines) >= 3 and "<div>" in pretty
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="soupstrainer-filter",
                domain="parse",
                group="filter",
                level="intermediate",
                title="SoupStrainer 只解析目标子树",
                goal="用 SoupStrainer 限制只解析 class=content 的节点，忽略导航。",
                summary="解析结果中不含 nav。",
                sample="text=正文\nhas_nav=False\nPASS",
                install=BS4_INSTALL,
                run="python examples/soupstrainer_filter.py",
                explain=[
                    {"target": "SoupStrainer", "text": "解析阶段过滤器，减少内存与后续查询成本。"},
                    {"target": "parse_only=", "text": "传给 BeautifulSoup 构造函数。"},
                ],
                modify=[{"change": "按标签名过滤", "how": "SoupStrainer('p') 只保留 p。"}],
                limits="被过滤掉的节点无法再通过导航访问。",
                refs=["bs4-docs"],
                tags=["SoupStrainer"],
                related=["css-select-find"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """SoupStrainer 按需解析。"""
                from bs4 import BeautifulSoup, SoupStrainer

                HTML = """
                <html><body>
                  <nav>导航</nav>
                  <div class="content">正文</div>
                </body></html>
                """


                def main() -> None:
                    only = SoupStrainer("div", class_="content")
                    soup = BeautifulSoup(HTML, "html.parser", parse_only=only)
                    text = soup.get_text(strip=True)
                    print(f"text={text}")
                    print(f"has_nav={'导航' in soup.get_text()}")
                    assert text == "正文" and "导航" not in soup.get_text()
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="get-text-separator",
                domain="extract",
                group="text",
                level="basic",
                title="get_text 合并多节点文本",
                goal="用 separator 与 strip 把多段段落合并成一行可读文本。",
                summary="段落以 | 连接。",
                sample="text=第一段|第二段\nPASS",
                install=BS4_INSTALL,
                run="python examples/get_text_separator.py",
                explain=[
                    {"target": "get_text(separator, strip)", "text": "递归收集后代文本并拼接。"},
                ],
                modify=[{"change": "只取直接子文本", "how": "用 .strings 自行过滤。"}],
                limits="脚本/样式标签文本也会被收集，需先 decompose。",
                refs=["bs4-docs"],
                tags=["get_text"],
                related=["extract-links-attrs"],
                verification=local_v(),
                packages=["beautifulsoup4"],
            ),
            textwrap.dedent(
                '''\
                """get_text 合并文本。"""
                from bs4 import BeautifulSoup

                HTML = "<article><p> 第一段 </p><p> 第二段 </p></article>"


                def main() -> None:
                    soup = BeautifulSoup(HTML, "html.parser")
                    text = soup.article.get_text("|", strip=True)
                    print(f"text={text}")
                    assert text == "第一段|第二段"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    emit_package(
        "beautifulsoup4",
        meta={
            "title": "beautifulsoup4 Gallery",
            "package": "beautifulsoup4",
            "port": 4501,
            "description": "beautifulsoup4：解析与遍历 HTML/XML，用标签树完成抽取、改写与格式化。",
        },
        taxonomy=[
            {
                "id": "parse",
                "name": "解析文档",
                "description": "HTML/XML 解析与按需过滤。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["html", "HTML"], ["xml", "XML"], ["filter", "SoupStrainer"]],
            },
            {
                "id": "select",
                "name": "选择节点",
                "description": "CSS 选择器定位。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["css", "CSS 选择器"]],
            },
            {
                "id": "navigate",
                "name": "树导航",
                "description": "父子兄弟遍历。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["tree", "树关系"]],
            },
            {
                "id": "extract",
                "name": "抽取内容",
                "description": "属性与文本抽取。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["attrs", "属性"], ["text", "文本"]],
            },
            {
                "id": "modify",
                "name": "改写树",
                "description": "删除与修改节点。",
                "color": "violet",
                "kind": "outcome",
                "groups": [["edit", "编辑"]],
            },
            {
                "id": "output",
                "name": "输出",
                "description": "美化与序列化。",
                "color": "slate",
                "kind": "outcome",
                "groups": [["format", "格式化"]],
            },
        ],
        versions={
            "python": ">=3.10",
            "as_of": DATE,
            "packages": {"beautifulsoup4": "4.13.4", "lxml": "installed"},
            "notes": "html.parser 内置；XML 案例依赖 lxml。",
        },
        refs={
            "bs4-docs": {
                "title": "Beautiful Soup Documentation",
                "url": "https://www.crummy.com/software/BeautifulSoup/bs4/doc/",
            },
            "bs4-css": {
                "title": "CSS selectors (SoupSieve)",
                "url": "https://www.crummy.com/software/BeautifulSoup/bs4/doc/#css-selectors",
            },
        },
        requirements="beautifulsoup4>=4.12\nlxml>=4.9\n",
        research_tasks=f"""# TASKS：beautifulsoup4
- ✅ 解析 HTML / XML
- ✅ CSS 选择、树导航、属性/文本抽取
- ✅ decompose 改写、prettify、SoupStrainer
未覆盖：⬜ 自定义 formatter 细节、编码侦测进阶
调研日期：{DATE}
""",
        research_sources="""# SOURCES：beautifulsoup4
- https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- https://pypi.org/project/beautifulsoup4/
""",
        readme=f"""# beautifulsoup4 Gallery

`beautifulsoup4` 操作案例库。共 **9** 个案例（本地实跑）。

```bash
cd Gallery_Taxonomy/info-knowledge/beautifulsoup4
pip install -r requirements.txt
python3 examples/parse_html_basic.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4501
```
""",
        cases=cases,
    )


# ---------------------------------------------------------------------------
# pytesseract (formal — no tesseract binary)
# ---------------------------------------------------------------------------


def build_pytesseract() -> None:
    formal_note = (
        f"{DATE} 本机无 tesseract 可执行文件；案例仅做 import/API 形式分析，"
        "不宣称 OCR 本地成功（见 reports/VERIFY.md）"
    )
    cases = []

    cases.append(
        (
            case(
                id="import-api-surface",
                domain="setup",
                group="api",
                level="basic",
                title="导入 pytesseract 并枚举 OCR 入口",
                goal="确认包可导入，并列出 image_to_string / image_to_data 等公开入口。",
                summary="列出关键 API 名称；检测 tesseract 是否可用。",
                sample="apis=['image_to_string', ...]\nhas_binary=False\nPASS",
                install=["pip install pytesseract pillow", "# 另需系统安装 tesseract 才能真实 OCR"],
                run="python examples/import_api_surface.py",
                explain=[
                    {"target": "import pytesseract", "text": "Python 包装层；真正识别由外部 tesseract 二进制完成。"},
                ],
                modify=[{"change": "打印 __version__", "how": "getattr(pytesseract, '__version__', None)。"}],
                limits="无 tesseract 时调用 OCR API 会抛 TesseractNotFoundError。",
                refs=["pytess-pypi"],
                tags=["import", "API"],
                related=["detect-tesseract-binary"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """导入并枚举 pytesseract OCR 入口（形式分析）。"""
                import pytesseract

                NEEDED = [
                    "image_to_string",
                    "image_to_data",
                    "image_to_boxes",
                    "image_to_osd",
                    "image_to_pdf_or_hocr",
                    "get_languages",
                ]


                def main() -> None:
                    apis = [n for n in NEEDED if callable(getattr(pytesseract, n, None))]
                    print(f"apis={apis}")
                    assert apis == NEEDED
                    try:
                        pytesseract.get_tesseract_version()
                        has_binary = True
                    except pytesseract.TesseractNotFoundError:
                        has_binary = False
                    print(f"has_binary={has_binary}")
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="detect-tesseract-binary",
                domain="setup",
                group="binary",
                level="basic",
                title="检测 tesseract 二进制是否可用",
                goal="调用 get_tesseract_version；缺失时捕获 TesseractNotFoundError 并给出安装提示。",
                summary="明确报告二进制缺失（形式验证环境）。",
                sample="status=missing\nPASS",
                install=["pip install pytesseract", "brew install tesseract  # macOS 示例"],
                run="python examples/detect_tesseract_binary.py",
                explain=[
                    {"target": "get_tesseract_version()", "text": "探测 PATH / tesseract_cmd 指向的二进制。"},
                    {"target": "TesseractNotFoundError", "text": "找不到可执行文件时抛出。"},
                ],
                modify=[{"change": "自定义路径", "how": "设置 pytesseract.pytesseract.tesseract_cmd。"}],
                limits="仅检测可用性，不执行 OCR。",
                refs=["pytess-pypi"],
                tags=["tesseract", "binary"],
                related=["override-tesseract-cmd"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """检测 tesseract 二进制（形式分析，不假装 OCR 成功）。"""
                import pytesseract


                def main() -> None:
                    try:
                        ver = str(pytesseract.get_tesseract_version())
                        print(f"status=found version={ver}")
                    except pytesseract.TesseractNotFoundError as exc:
                        print("status=missing")
                        print(f"error_type={type(exc).__name__}")
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="image-to-string-signature",
                domain="ocr-api",
                group="string",
                level="basic",
                title="分析 image_to_string 函数签名",
                goal="用 inspect 读取 image_to_string 参数（lang/config/timeout 等），不调用 OCR。",
                summary="确认关键参数存在于签名中。",
                sample="params 含 image,lang,config,timeout\nPASS",
                install=["pip install pytesseract"],
                run="python examples/image_to_string_signature.py",
                explain=[
                    {"target": "image_to_string", "text": "最常用入口：图像 → 纯文本。"},
                    {"target": "lang / config", "text": "语言包与 tesseract CLI 额外参数。"},
                ],
                modify=[{"change": "查看 docstring", "how": "print(inspect.getdoc(...))。"}],
                limits="签名分析不等于 OCR 正确性验证。",
                refs=["pytess-pypi"],
                tags=["image_to_string", "inspect"],
                related=["custom-config-params"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """形式分析 image_to_string 签名。"""
                import inspect
                import pytesseract


                def main() -> None:
                    sig = inspect.signature(pytesseract.image_to_string)
                    params = list(sig.parameters)
                    print(f"params={params}")
                    for name in ("image", "lang", "config", "timeout"):
                        assert name in params, name
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="image-to-data-output-keys",
                domain="ocr-api",
                group="data",
                level="intermediate",
                title="梳理 image_to_data 字典输出字段",
                goal="阅读 Output.DICT 约定，列出 level/left/top/width/height/text/conf 等键。",
                summary="列出 DICT 输出关键键名。",
                sample="keys 含 text,conf,left,top\nPASS",
                install=["pip install pytesseract"],
                run="python examples/image_to_data_output_keys.py",
                explain=[
                    {"target": "image_to_data(..., output_type=Output.DICT)", "text": "返回按列对齐的字典，便于框选与置信度过滤。"},
                    {"target": "Output", "text": "STRING/BYTES/DICT/DATAFRAME 等输出类型。"},
                ],
                modify=[{"change": "改用 DATAFRAME", "how": "需安装 pandas。"}],
                limits="无二进制时无法得到真实 data 行。",
                refs=["pytess-pypi"],
                tags=["image_to_data", "Output.DICT"],
                related=["image-to-boxes-api"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """形式分析 image_to_data / Output。"""
                import inspect
                import pytesseract
                from pytesseract import Output


                EXPECTED = ["level", "page_num", "block_num", "par_num", "line_num", "word_num",
                            "left", "top", "width", "height", "conf", "text"]


                def main() -> None:
                    assert hasattr(Output, "DICT")
                    sig = inspect.signature(pytesseract.image_to_data)
                    assert "output_type" in sig.parameters
                    # 官方 DICT 列名（形式约定，非实测 OCR）
                    print(f"dict_keys={EXPECTED}")
                    print(f"output_types={[x for x in dir(Output) if x.isupper()]}")
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="image-to-boxes-api",
                domain="ocr-api",
                group="boxes",
                level="intermediate",
                title="分析 image_to_boxes 字符框 API",
                goal="确认 image_to_boxes 可调用并理解其返回字符级边框文本格式。",
                summary="签名与 docstring 片段可读。",
                sample="has_image_param=True\nPASS",
                install=["pip install pytesseract"],
                run="python examples/image_to_boxes_api.py",
                explain=[
                    {"target": "image_to_boxes", "text": "返回每个字符的边界框（tesseract batch.still 格式）。"},
                ],
                modify=[{"change": "结合 PIL 画框", "how": "解析 boxes 行后 ImageDraw.rectangle。"}],
                limits="形式分析；真实框坐标需 tesseract。",
                refs=["pytess-pypi"],
                tags=["image_to_boxes"],
                related=["image-to-data-output-keys"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """形式分析 image_to_boxes。"""
                import inspect
                import pytesseract


                def main() -> None:
                    fn = pytesseract.image_to_boxes
                    sig = inspect.signature(fn)
                    print(f"params={list(sig.parameters)}")
                    doc = (inspect.getdoc(fn) or "")[:120]
                    print(f"doc_prefix={doc!r}")
                    assert "image" in sig.parameters
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="image-to-osd-api",
                domain="ocr-api",
                group="osd",
                level="intermediate",
                title="分析 image_to_osd 方向与脚本检测 API",
                goal="确认 OSD 入口存在，并说明其用于页方向/脚本检测而非正文 OCR。",
                summary="OSD API 可导入。",
                sample="api=image_to_osd\nPASS",
                install=["pip install pytesseract"],
                run="python examples/image_to_osd_api.py",
                explain=[
                    {"target": "image_to_osd", "text": "Orientation and Script Detection，输出 Rotate/Script 等字段。"},
                ],
                modify=[{"change": "解析 Rotate", "how": "对 OSD 文本按行拆分取键值。"}],
                limits="需要 tesseract 编译支持 OSD 及对应 traineddata。",
                refs=["pytess-pypi"],
                tags=["OSD"],
                related=["image-to-string-signature"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """形式分析 image_to_osd。"""
                import inspect
                import pytesseract


                def main() -> None:
                    fn = pytesseract.image_to_osd
                    print(f"api={fn.__name__}")
                    print(f"params={list(inspect.signature(fn).parameters)}")
                    assert callable(fn)
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="custom-config-params",
                domain="config",
                group="cli",
                level="intermediate",
                title="整理常用 --psm/--oem 配置字符串",
                goal="构造传给 image_to_string 的 config 字符串，并说明 PSM/OEM 含义（不执行 OCR）。",
                summary="生成合法 config 示例。",
                sample="config=--oem 3 --psm 6\nPASS",
                install=["pip install pytesseract"],
                run="python examples/custom_config_params.py",
                explain=[
                    {"target": "--psm", "text": "Page segmentation mode；6=假设统一文字块。"},
                    {"target": "--oem", "text": "OCR Engine Mode；3=默认按可用引擎。"},
                ],
                modify=[{"change": "单行文本", "how": "改用 --psm 7。"}],
                limits="错误 PSM 会导致空结果；需实机 OCR 调参。",
                refs=["tesseract-psm"],
                tags=["psm", "oem", "config"],
                related=["image-to-string-signature"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """整理 tesseract config 字符串（形式分析）。"""

                PSM = {
                    3: "全自动分页（默认）",
                    6: "假定单一均匀文字块",
                    7: "将图像视为单行文本",
                    11: "稀疏文本",
                }
                OEM = {0: "Legacy", 1: "LSTM", 2: "Legacy+LSTM", 3: "默认"}


                def main() -> None:
                    config = "--oem 3 --psm 6"
                    print(f"config={config}")
                    print(f"psm_meanings={PSM}")
                    print(f"oem_meanings={OEM}")
                    assert "--psm" in config and "--oem" in config
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="override-tesseract-cmd",
                domain="config",
                group="path",
                level="basic",
                title="覆盖 tesseract_cmd 路径属性",
                goal="读写 pytesseract.pytesseract.tesseract_cmd，演示自定义二进制路径的方式。",
                summary="属性可读写并恢复。",
                sample="overridden=True\nrestored=True\nPASS",
                install=["pip install pytesseract"],
                run="python examples/override_tesseract_cmd.py",
                explain=[
                    {"target": "pytesseract.tesseract_cmd", "text": "指向 tesseract 可执行文件的路径字符串。"},
                ],
                modify=[{"change": "Windows", "how": "设为 r'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'。"}],
                limits="错误路径只会在真正调用 OCR 时失败。",
                refs=["pytess-pypi"],
                tags=["tesseract_cmd"],
                related=["detect-tesseract-binary"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """覆盖 tesseract_cmd（形式分析，不调用 OCR）。"""
                import pytesseract


                def main() -> None:
                    mod = pytesseract.pytesseract
                    original = mod.tesseract_cmd
                    mod.tesseract_cmd = "/tmp/fake-tesseract-for-api-test"
                    overridden = mod.tesseract_cmd.endswith("fake-tesseract-for-api-test")
                    mod.tesseract_cmd = original
                    restored = mod.tesseract_cmd == original
                    print(f"overridden={overridden}")
                    print(f"restored={restored}")
                    assert overridden and restored
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="get-languages-api",
                domain="ocr-api",
                group="lang",
                level="basic",
                title="分析 get_languages 语言包查询 API",
                goal="确认 get_languages 签名；在无二进制时捕获异常而不伪造语言列表。",
                summary="API 存在；无二进制则记录错误类型。",
                sample="callable=True\nstatus=no_binary\nPASS",
                install=["pip install pytesseract", "# 语言包如 eng/chi_sim 随 tesseract 安装"],
                run="python examples/get_languages_api.py",
                explain=[
                    {"target": "get_languages", "text": "查询 tesseract 已安装的 traineddata 语言码。"},
                ],
                modify=[{"change": "指定 config", "how": "部分版本支持向底层传参。"}],
                limits="语言列表来自本机 tessdata，不可在无二进制时捏造。",
                refs=["pytess-pypi"],
                tags=["get_languages", "lang"],
                related=["detect-tesseract-binary"],
                verification=formal_v(formal_note),
                packages=["pytesseract"],
            ),
            textwrap.dedent(
                '''\
                """形式分析 get_languages；无二进制时不伪造结果。"""
                import inspect
                import pytesseract


                def main() -> None:
                    fn = pytesseract.get_languages
                    print(f"callable={callable(fn)}")
                    print(f"params={list(inspect.signature(fn).parameters)}")
                    try:
                        langs = fn()
                        print(f"status=ok langs={langs[:5]}")
                    except pytesseract.TesseractNotFoundError:
                        print("status=no_binary")
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    emit_package(
        "pytesseract",
        meta={
            "title": "pytesseract Gallery",
            "package": "pytesseract",
            "port": 4502,
            "description": "pytesseract：Tesseract OCR 的 Python 封装，把图像转为文本、框数据与 OSD。",
        },
        taxonomy=[
            {
                "id": "setup",
                "name": "环境与导入",
                "description": "包装层导入与二进制探测。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["api", "API 表面"], ["binary", "二进制"]],
            },
            {
                "id": "ocr-api",
                "name": "OCR API 分析",
                "description": "字符串/数据/框/OSD/语言查询入口。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["string", "image_to_string"],
                    ["data", "image_to_data"],
                    ["boxes", "boxes"],
                    ["osd", "OSD"],
                    ["lang", "语言"],
                ],
            },
            {
                "id": "config",
                "name": "配置",
                "description": "CLI 参数与路径覆盖。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["cli", "PSM/OEM"], ["path", "tesseract_cmd"]],
            },
        ],
        versions={
            "python": ">=3.10",
            "as_of": DATE,
            "packages": {"pytesseract": "0.3.13", "Pillow": "12.x"},
            "notes": "本环境无 tesseract 二进制；案例均为 formal（import/API 分析）。",
        },
        refs={
            "pytess-pypi": {
                "title": "pytesseract on PyPI",
                "url": "https://pypi.org/project/pytesseract/",
            },
            "tesseract-psm": {
                "title": "Tesseract PSM documentation",
                "url": "https://github.com/tesseract-ocr/tesseract/blob/main/doc/tesseract.1.asc",
            },
        },
        requirements="pytesseract>=0.3.10\nPillow>=9.0\n",
        research_tasks=f"""# TASKS：pytesseract
- ✅ API 表面 / 二进制探测 / tesseract_cmd
- ✅ image_to_string/data/boxes/osd 签名与约定
- ✅ PSM/OEM config、get_languages
未覆盖：⬜ 真实 OCR 端到端（缺 tesseract 二进制）
调研日期：{DATE}
验证策略：formal（禁止伪造 local OCR 成功）
""",
        research_sources="""# SOURCES：pytesseract
- https://pypi.org/project/pytesseract/
- https://github.com/madmaze/pytesseract
- https://github.com/tesseract-ocr/tesseract
""",
        readme=f"""# pytesseract Gallery

`pytesseract` 操作案例库。共 **9** 个案例。

当前环境 **未安装 tesseract 二进制**，验证状态均为 `formal`（import/API 分析），不宣称 OCR 本地成功。

```bash
cd Gallery_Taxonomy/info-knowledge/pytesseract
pip install -r requirements.txt
# 可选：brew install tesseract
python3 examples/import_api_surface.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4502
```
""",
        cases=cases,
    )


# ---------------------------------------------------------------------------
# langchain-text-splitters
# ---------------------------------------------------------------------------


def build_lts() -> None:
    install = ["pip install langchain-text-splitters"]
    cases = []

    cases.append(
        (
            case(
                id="recursive-char-split",
                domain="char",
                group="recursive",
                level="basic",
                title="RecursiveCharacter 按长度切分长文",
                goal="用 RecursiveCharacterTextSplitter 把长文本切成固定大小块并保留 overlap。",
                summary="得到多块且块长不超过 chunk_size。",
                sample="n_chunks>=3\nmax_len<=50\nPASS",
                install=install,
                run="python examples/recursive_char_split.py",
                explain=[
                    {"target": "chunk_size / chunk_overlap", "text": "目标块大小与相邻块重叠字符数。"},
                    {"target": "separators", "text": "按优先级尝试分隔符，尽量在自然边界切开。"},
                ],
                modify=[{"change": "增大 overlap", "how": "提升检索上下文连续性。"}],
                limits="按字符而非 token；多语言词边界需自定义 separators。",
                refs=["lts-docs"],
                tags=["RecursiveCharacterTextSplitter"],
                related=["character-separator-split"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                '''\
                """RecursiveCharacterTextSplitter 切分。"""
                from langchain_text_splitters import RecursiveCharacterTextSplitter

                TEXT = ("段落甲。" * 8) + "\\n\\n" + ("段落乙。" * 8)


                def main() -> None:
                    splitter = RecursiveCharacterTextSplitter(chunk_size=50, chunk_overlap=10)
                    chunks = splitter.split_text(TEXT)
                    print(f"n_chunks={len(chunks)}")
                    print(f"max_len={max(len(c) for c in chunks)}")
                    assert len(chunks) >= 3 and max(len(c) for c in chunks) <= 50
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="character-separator-split",
                domain="char",
                group="character",
                level="basic",
                title="CharacterTextSplitter 按分隔符切开",
                goal="指定 separator='\\n\\n'，按段落边界切分并限制块大小。",
                summary="按空行分成多块。",
                sample="chunks 含两段开头\nPASS",
                install=install,
                run="python examples/character_separator_split.py",
                explain=[
                    {"target": "CharacterTextSplitter", "text": "先按 separator 拆，再合并到 chunk_size。"},
                ],
                modify=[{"change": "separator='。'", "how": "按中文句号切。"}],
                limits="分隔符不在文本中时可能退化为硬切。",
                refs=["lts-docs"],
                tags=["CharacterTextSplitter"],
                related=["recursive-char-split"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                '''\
                """CharacterTextSplitter 按分隔符。"""
                from langchain_text_splitters import CharacterTextSplitter

                TEXT = "第一段内容足够长用于演示。\\n\\n第二段内容同样足够长用于演示。"


                def main() -> None:
                    splitter = CharacterTextSplitter(
                        separator="\\n\\n", chunk_size=40, chunk_overlap=0
                    )
                    chunks = splitter.split_text(TEXT)
                    print(f"chunks={chunks}")
                    assert any("第一段" in c for c in chunks)
                    assert any("第二段" in c for c in chunks)
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="markdown-header-split",
                domain="structure",
                group="markdown",
                level="intermediate",
                title="按 Markdown 标题层级切分并保留元数据",
                goal="用 MarkdownHeaderTextSplitter 按 # / ## 切开，块 metadata 带标题路径。",
                summary="得到带 Header 元数据的文档块。",
                sample="n>=2 metadata 含 Header 1\nPASS",
                install=install,
                run="python examples/markdown_header_split.py",
                explain=[
                    {"target": "headers_to_split_on", "text": "指定哪些标题级别作为切分边界。"},
                    {"target": "metadata", "text": "每个块携带所属标题文本。"},
                ],
                modify=[{"change": "加入 ###", "how": "扩展 headers 列表。"}],
                limits="非标准 Markdown 标题可能无法识别。",
                refs=["lts-docs"],
                tags=["MarkdownHeaderTextSplitter"],
                related=["html-header-split"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                '''\
                """MarkdownHeaderTextSplitter。"""
                from langchain_text_splitters import MarkdownHeaderTextSplitter

                MD = """# 总览
                引言。
                ## 安装
                安装步骤。
                ## 用法
                用法说明。
                """


                def main() -> None:
                    splitter = MarkdownHeaderTextSplitter(
                        headers_to_split_on=[("#", "Header 1"), ("##", "Header 2")]
                    )
                    docs = splitter.split_text(MD)
                    print(f"n={len(docs)}")
                    print(f"meta0={docs[0].metadata}")
                    assert len(docs) >= 2
                    assert any("Header 1" in d.metadata for d in docs)
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="html-header-split",
                domain="structure",
                group="html",
                level="intermediate",
                title="按 HTML 标题标签切分页面正文",
                goal="用 HTMLHeaderTextSplitter 按 h1/h2 切分 HTML 字符串。",
                summary="生成多块并带标题元数据。",
                sample="n>=2\nPASS",
                install=install,
                run="python examples/html_header_split.py",
                explain=[
                    {"target": "HTMLHeaderTextSplitter", "text": "按标题标签切分 HTML 内容。"},
                ],
                modify=[{"change": "加入 h3", "how": "headers_to_split_on 增加 ('h3','Header 3')。"}],
                limits="复杂 DOM/脚本内容可能需先清洗。",
                refs=["lts-docs"],
                tags=["HTMLHeaderTextSplitter"],
                related=["markdown-header-split"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                '''\
                """HTMLHeaderTextSplitter。"""
                from langchain_text_splitters import HTMLHeaderTextSplitter

                HTML = """
                <html><body>
                <h1>产品</h1><p>介绍A</p>
                <h2>定价</h2><p>介绍B</p>
                </body></html>
                """


                def main() -> None:
                    splitter = HTMLHeaderTextSplitter(
                        headers_to_split_on=[("h1", "Header 1"), ("h2", "Header 2")]
                    )
                    docs = splitter.split_text(HTML)
                    print(f"n={len(docs)}")
                    for d in docs:
                        print(d.metadata, d.page_content[:40])
                    assert len(docs) >= 2
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="python-code-split",
                domain="code",
                group="python",
                level="intermediate",
                title="按 Python 语法结构切分源码",
                goal="用 Language.PYTHON 分隔符或 PythonCodeTextSplitter 切开函数级代码。",
                summary="类/函数边界附近产生多块。",
                sample="n_chunks>=2\nPASS",
                install=install,
                run="python examples/python_code_split.py",
                explain=[
                    {"target": "from_language(Language.PYTHON)", "text": "使用面向 Python 的分隔符优先级。"},
                ],
                modify=[{"change": "Language.JS", "how": "切分 JavaScript。"}],
                limits="不是完整 AST 切片；极端格式可能切坏。",
                refs=["lts-docs"],
                tags=["Language.PYTHON", "code"],
                related=["language-js-split"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                """\
                '''按 Python 语言分隔符切分。'''
                from langchain_text_splitters import RecursiveCharacterTextSplitter, Language

                CODE = (
                    "class A:\\n"
                    "    def f(self):\\n"
                    "        return 1\\n\\n"
                    "class B:\\n"
                    "    def g(self):\\n"
                    "        return 2\\n"
                )


                def main() -> None:
                    splitter = RecursiveCharacterTextSplitter.from_language(
                        language=Language.PYTHON, chunk_size=80, chunk_overlap=0
                    )
                    chunks = splitter.split_text(CODE)
                    print(f"n_chunks={len(chunks)}")
                    print(chunks[0][:60])
                    assert len(chunks) >= 2
                    print("PASS")


                if __name__ == "__main__":
                    main()
                """
            ).replace("'''按 Python 语言分隔符切分。'''", '"""按 Python 语言分隔符切分。"""'),
        )
    )

    cases.append(
        (
            case(
                id="language-js-split",
                domain="code",
                group="js",
                level="intermediate",
                title="按 JavaScript 语言分隔符切分",
                goal="使用 Language.JS 对函数与类声明友好的分隔符切分 JS 源码。",
                summary="得到多块 JS 片段。",
                sample="n_chunks>=2\nPASS",
                install=install,
                run="python examples/language_js_split.py",
                explain=[
                    {"target": "Language.JS", "text": "内置 JS/TS 风格分隔符列表。"},
                ],
                modify=[{"change": "Language.TS", "how": "若枚举可用则切换。"}],
                limits="仍按文本分隔，不做完整语法解析。",
                refs=["lts-docs"],
                tags=["Language.JS"],
                related=["python-code-split"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                '''\
                """按 JS 语言分隔符切分。"""
                from langchain_text_splitters import RecursiveCharacterTextSplitter, Language

                CODE = """
                function alpha() {
                  return 1;
                }

                function beta() {
                  return 2;
                }
                """


                def main() -> None:
                    splitter = RecursiveCharacterTextSplitter.from_language(
                        language=Language.JS, chunk_size=60, chunk_overlap=0
                    )
                    chunks = splitter.split_text(CODE)
                    print(f"n_chunks={len(chunks)}")
                    assert len(chunks) >= 2
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="recursive-json-split",
                domain="structure",
                group="json",
                level="intermediate",
                title="RecursiveJsonSplitter 切分嵌套 JSON",
                goal="把大型嵌套 JSON 转成多段较小 JSON 字符串，便于嵌入。",
                summary="输出多段 JSON 文本块。",
                sample="n>=2\nPASS",
                install=install,
                run="python examples/recursive_json_split.py",
                explain=[
                    {"target": "RecursiveJsonSplitter", "text": "尽量在 JSON 结构边界处切分。"},
                    {"target": "split_json / split_text", "text": "可传入 dict 或 JSON 字符串。"},
                ],
                modify=[{"change": "调 max_chunk_size", "how": "控制每块大致体积。"}],
                limits="切分后单块可能不是完整可独立解析的业务对象。",
                refs=["lts-docs"],
                tags=["RecursiveJsonSplitter"],
                related=["create-documents-meta"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                '''\
                """RecursiveJsonSplitter。"""
                from langchain_text_splitters import RecursiveJsonSplitter

                DATA = {
                    "users": [{"id": i, "name": f"u{i}", "bio": "x" * 20} for i in range(12)]
                }


                def main() -> None:
                    splitter = RecursiveJsonSplitter(max_chunk_size=200)
                    chunks = splitter.split_text(json_data=DATA) if False else splitter.split_json(json_data=DATA)
                    # split_json returns list[dict] in many versions; normalize to strings
                    if chunks and isinstance(chunks[0], dict):
                        import json as _json
                        texts = [_json.dumps(c, ensure_ascii=False) for c in chunks]
                    else:
                        texts = list(chunks)
                    print(f"n={len(texts)}")
                    print(texts[0][:80])
                    assert len(texts) >= 2
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="create-documents-meta",
                domain="docs",
                group="documents",
                level="basic",
                title="create_documents 批量生成带 metadata 的 Document",
                goal="对多篇原文调用 create_documents，附加 source 元数据。",
                summary="Document 列表含 page_content 与 metadata。",
                sample="n_docs>=2 source=demo.md\nPASS",
                install=install,
                run="python examples/create_documents_meta.py",
                explain=[
                    {"target": "create_documents", "text": "切分后包装为 Document 对象。"},
                    {"target": "metadatas", "text": "与 texts 对齐的元数据列表。"},
                ],
                modify=[{"change": "加 page 字段", "how": "在 metadatas 中写入 page 号。"}],
                limits="Document 类型来自 langchain_core（传递依赖）。",
                refs=["lts-docs"],
                tags=["create_documents", "Document"],
                related=["recursive-char-split"],
                verification=local_v(),
                packages=["langchain-text-splitters"],
            ),
            textwrap.dedent(
                '''\
                """create_documents 附加 metadata。"""
                from langchain_text_splitters import RecursiveCharacterTextSplitter

                TEXTS = [
                    "文档甲。" + ("内容" * 30),
                    "文档乙。" + ("内容" * 30),
                ]


                def main() -> None:
                    splitter = RecursiveCharacterTextSplitter(chunk_size=40, chunk_overlap=0)
                    docs = splitter.create_documents(
                        TEXTS, metadatas=[{"source": "demo.md"}, {"source": "demo.md"}]
                    )
                    print(f"n_docs={len(docs)}")
                    print(f"meta0={docs[0].metadata}")
                    assert len(docs) >= 2
                    assert docs[0].metadata.get("source") == "demo.md"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    emit_package(
        "langchain-text-splitters",
        meta={
            "title": "langchain-text-splitters Gallery",
            "package": "langchain-text-splitters",
            "port": 4503,
            "description": "langchain-text-splitters：把长文本/Markdown/HTML/代码/JSON 切成检索友好的块。",
        },
        taxonomy=[
            {
                "id": "char",
                "name": "字符切分",
                "description": "Recursive / Character 切分。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["recursive", "Recursive"], ["character", "Character"]],
            },
            {
                "id": "structure",
                "name": "结构感知",
                "description": "Markdown / HTML / JSON。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["markdown", "Markdown"], ["html", "HTML"], ["json", "JSON"]],
            },
            {
                "id": "code",
                "name": "代码切分",
                "description": "按语言分隔符。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["python", "Python"], ["js", "JavaScript"]],
            },
            {
                "id": "docs",
                "name": "Document 封装",
                "description": "create_documents 与 metadata。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["documents", "Document"]],
            },
        ],
        versions={
            "python": ">=3.10",
            "as_of": DATE,
            "packages": {"langchain-text-splitters": "0.0.2+"},
            "notes": "API 随 LangChain 版本演进；以本机可导入符号为准。",
        },
        refs={
            "lts-docs": {
                "title": "Text splitters",
                "url": "https://python.langchain.com/docs/how_to/#text-splitters",
            }
        },
        requirements="langchain-text-splitters>=0.0.2\n",
        research_tasks=f"""# TASKS：langchain-text-splitters
- ✅ Recursive/Character
- ✅ Markdown/HTML headers、JSON
- ✅ Language PYTHON/JS、create_documents
未覆盖：⬜ TokenTextSplitter（需 tiktoken）、Spacy/NLTK
调研日期：{DATE}
""",
        research_sources="""# SOURCES：langchain-text-splitters
- https://python.langchain.com/docs/how_to/#text-splitters
- https://pypi.org/project/langchain-text-splitters/
""",
        readme=f"""# langchain-text-splitters Gallery

`langchain-text-splitters` 操作案例库。共 **8** 个案例（本地实跑）。

```bash
cd Gallery_Taxonomy/info-knowledge/langchain-text-splitters
pip install -r requirements.txt
python3 examples/recursive_char_split.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4503
```
""",
        cases=cases,
    )


# ---------------------------------------------------------------------------
# feedparser
# ---------------------------------------------------------------------------


def build_feedparser() -> None:
    install = ["pip install feedparser"]
    cases = []

    cases.append(
        (
            case(
                id="parse-rss-string",
                domain="parse",
                group="rss",
                level="basic",
                title="解析 RSS 2.0 字符串订阅源",
                goal="feedparser.parse 读入 RSS XML，读取 channel 标题与条目数。",
                summary="解析成功且 bozo 为假。",
                sample="title=示例源\nn=1 bozo=False\nPASS",
                install=install,
                run="python examples/parse_rss_string.py",
                explain=[
                    {"target": "feedparser.parse", "text": "可接受 URL、文件路径或字符串/字节。"},
                    {"target": "feed / entries", "text": "频道元数据与条目列表。"},
                ],
                modify=[{"change": "parse(url)", "how": "传入 http(s) 地址（需网络）。"}],
                limits="远程 URL 依赖网络与源站可用性。",
                refs=["fp-docs"],
                tags=["RSS", "parse"],
                related=["parse-atom-string"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """解析 RSS 字符串。"""
                import feedparser

                RSS = """<?xml version="1.0"?>
                <rss version="2.0"><channel>
                  <title>示例源</title>
                  <link>https://example.com/</link>
                  <description>演示</description>
                  <item>
                    <title>第一条</title>
                    <link>https://example.com/1</link>
                    <guid>1</guid>
                  </item>
                </channel></rss>"""


                def main() -> None:
                    d = feedparser.parse(RSS)
                    print(f"title={d.feed.title}")
                    print(f"n={len(d.entries)} bozo={bool(d.bozo)}")
                    assert d.feed.title == "示例源" and len(d.entries) == 1 and not d.bozo
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="parse-atom-string",
                domain="parse",
                group="atom",
                level="basic",
                title="解析 Atom 订阅源字符串",
                goal="解析 Atom feed，读取 feed.title 与 entry.id。",
                summary="读出 Atom 条目标题。",
                sample="title=Atom源\nentry=Hello\nPASS",
                install=install,
                run="python examples/parse_atom_string.py",
                explain=[
                    {"target": "Atom", "text": "feedparser 统一映射到 feed/entries 结构。"},
                ],
                modify=[{"change": "读 summary", "how": "entry.summary / content。"}],
                limits="命名空间扩展字段可能落在 entry 的非常规键。",
                refs=["fp-docs"],
                tags=["Atom"],
                related=["parse-rss-string"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """解析 Atom 字符串。"""
                import feedparser

                ATOM = """<?xml version="1.0" encoding="utf-8"?>
                <feed xmlns="http://www.w3.org/2005/Atom">
                  <title>Atom源</title>
                  <link href="https://example.com/"/>
                  <updated>2024-01-01T00:00:00Z</updated>
                  <id>urn:ex:feed</id>
                  <entry>
                    <title>Hello</title>
                    <id>urn:ex:1</id>
                    <updated>2024-01-01T00:00:00Z</updated>
                    <link href="https://example.com/1"/>
                  </entry>
                </feed>"""


                def main() -> None:
                    d = feedparser.parse(ATOM)
                    print(f"title={d.feed.title}")
                    print(f"entry={d.entries[0].title}")
                    assert d.feed.title == "Atom源" and d.entries[0].title == "Hello"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="entry-title-link",
                domain="entries",
                group="fields",
                level="basic",
                title="读取条目 title/link/summary 字段",
                goal="遍历 entries，抽取标题、链接与摘要组成字典列表。",
                summary="得到规范化条目列表。",
                sample="items=[{'title': 'T', 'link': 'https://example.com/t', 'summary': 'S'}]\nPASS",
                install=install,
                run="python examples/entry_title_link.py",
                explain=[
                    {"target": "entry.link", "text": "主链接；多链接时见 entry.links。"},
                    {"target": "entry.summary", "text": "摘要或描述映射。"},
                ],
                modify=[{"change": "取 guid", "how": "entry.get('id') 或 entry.guid。"}],
                limits="缺字段时可能 AttributeKeyError，宜用 .get。",
                refs=["fp-docs"],
                tags=["entries", "fields"],
                related=["iterate-entries"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """抽取 entry 字段。"""
                import feedparser

                RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
                <title>F</title>
                <item>
                  <title>T</title>
                  <link>https://example.com/t</link>
                  <description>S</description>
                </item>
                </channel></rss>"""


                def main() -> None:
                    d = feedparser.parse(RSS)
                    items = [
                        {
                            "title": e.get("title"),
                            "link": e.get("link"),
                            "summary": e.get("summary"),
                        }
                        for e in d.entries
                    ]
                    print(f"items={items}")
                    assert items[0]["title"] == "T" and items[0]["link"].endswith("/t")
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="feed-metadata",
                domain="feed",
                group="meta",
                level="basic",
                title="读取频道 title/link/description 元数据",
                goal="从 d.feed 读取订阅源级元数据字段。",
                summary="打印频道信息。",
                sample="feed={'title': '元数据源', 'link': 'https://example.com/', 'description': '说明'}\nPASS",
                install=install,
                run="python examples/feed_metadata.py",
                explain=[
                    {"target": "d.feed", "text": "FeedParserDict，支持属性与字典访问。"},
                ],
                modify=[{"change": "读 language", "how": "d.feed.get('language')。"}],
                limits="不同格式字段完备性不同。",
                refs=["fp-docs"],
                tags=["feed", "metadata"],
                related=["parse-rss-string"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """读取 feed 元数据。"""
                import feedparser

                RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
                <title>元数据源</title>
                <link>https://example.com/</link>
                <description>说明</description>
                </channel></rss>"""


                def main() -> None:
                    d = feedparser.parse(RSS)
                    feed = {
                        "title": d.feed.get("title"),
                        "link": d.feed.get("link"),
                        "description": d.feed.get("description") or d.feed.get("subtitle"),
                    }
                    print(f"feed={feed}")
                    assert feed["title"] == "元数据源"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="date-parsed",
                domain="entries",
                group="time",
                level="intermediate",
                title="解析 pubDate 为 published_parsed 时间元组",
                goal="读取 entry.published_parsed，转为可比较的时间结构。",
                summary="年份为 2024。",
                sample="year=2024 month=1\nPASS",
                install=install,
                run="python examples/date_parsed.py",
                explain=[
                    {"target": "published_parsed", "text": "time.struct_time；解析失败则为 None。"},
                ],
                modify=[{"change": "用 updated_parsed", "how": "Atom 常用 updated。"}],
                limits="时区/格式怪异时 bozo 可能为真。",
                refs=["fp-docs"],
                tags=["published_parsed"],
                related=["entry-title-link"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """published_parsed 时间。"""
                import feedparser

                RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
                <title>F</title>
                <item>
                  <title>T</title>
                  <pubDate>Mon, 15 Jan 2024 12:00:00 GMT</pubDate>
                </item>
                </channel></rss>"""


                def main() -> None:
                    d = feedparser.parse(RSS)
                    st = d.entries[0].published_parsed
                    print(f"year={st.tm_year} month={st.tm_mon}")
                    assert st.tm_year == 2024 and st.tm_mon == 1
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="bozo-malformed",
                domain="robust",
                group="bozo",
                level="intermediate",
                title="处理畸形 XML 时的 bozo 标记",
                goal="解析不严格 XML，观察 bozo/bozo_exception，并尽量读取已恢复内容。",
                summary="bozo 为真但仍可能有部分字段。",
                sample="bozo=True\nPASS",
                install=install,
                run="python examples/bozo_malformed.py",
                explain=[
                    {"target": "bozo", "text": "为 True 表示检测到格式问题。"},
                    {"target": "bozo_exception", "text": "具体异常对象。"},
                ],
                modify=[{"change": "严格失败", "how": "生产中可在 bozo 时拒绝入库。"}],
                limits="容错结果不保证完整正确。",
                refs=["fp-docs"],
                tags=["bozo"],
                related=["parse-rss-string"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """畸形 feed 与 bozo。"""
                import feedparser

                BAD = """<?xml version="1.0"?><rss version="2.0"><channel>
                <title>坏源</title>
                <item><title>未闭合
                </channel></rss>"""


                def main() -> None:
                    d = feedparser.parse(BAD)
                    print(f"bozo={bool(d.bozo)}")
                    if d.bozo:
                        print(f"exc_type={type(d.bozo_exception).__name__}")
                    assert d.bozo
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="iterate-entries",
                domain="entries",
                group="batch",
                level="basic",
                title="批量遍历多条目并过滤标题关键字",
                goal="解析含多 item 的源，过滤标题包含「发布」的条目。",
                summary="过滤后剩一条。",
                sample="hit=['产品发布']\nPASS",
                install=install,
                run="python examples/iterate_entries.py",
                explain=[
                    {"target": "for entry in d.entries", "text": "按源中顺序迭代。"},
                ],
                modify=[{"change": "按时间排序", "how": "用 published_parsed 作 key。"}],
                limits="分页/增量需结合 etag/modified（另案）。",
                refs=["fp-docs"],
                tags=["iterate", "filter"],
                related=["entry-title-link"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """遍历并过滤条目。"""
                import feedparser

                RSS = """<?xml version="1.0"?><rss version="2.0"><channel>
                <title>F</title>
                <item><title>日常笔记</title></item>
                <item><title>产品发布</title></item>
                <item><title>随笔</title></item>
                </channel></rss>"""


                def main() -> None:
                    d = feedparser.parse(RSS)
                    hit = [e.title for e in d.entries if "发布" in e.title]
                    print(f"hit={hit}")
                    assert hit == ["产品发布"]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="content-encoded",
                domain="entries",
                group="content",
                level="intermediate",
                title="读取 content:encoded 正文内容列表",
                goal="解析带 content:encoded 的 RSS，从 entry.content 取 HTML 正文。",
                summary="读出 content value。",
                sample="html 含 <b>粗体</b>\nPASS",
                install=install,
                run="python examples/content_encoded.py",
                explain=[
                    {"target": "entry.content", "text": "列表，元素含 type/value。"},
                    {"target": "content:encoded", "text": "常用全文扩展命名空间。"},
                ],
                modify=[{"change": "去 HTML", "how": "再用 BeautifulSoup 抽文本。"}],
                limits="无 content 时回退 summary。",
                refs=["fp-docs"],
                tags=["content", "encoded"],
                related=["entry-title-link"],
                verification=local_v(),
                packages=["feedparser"],
            ),
            textwrap.dedent(
                '''\
                """读取 content:encoded。"""
                import feedparser

                RSS = """<?xml version="1.0"?>
                <rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/">
                <channel>
                  <title>F</title>
                  <item>
                    <title>T</title>
                    <content:encoded><![CDATA[<p>正文<b>粗体</b></p>]]></content:encoded>
                  </item>
                </channel></rss>"""


                def main() -> None:
                    d = feedparser.parse(RSS)
                    e = d.entries[0]
                    html = e.content[0].value if e.get("content") else e.get("summary")
                    print(f"html={html}")
                    assert "粗体" in html
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    emit_package(
        "feedparser",
        meta={
            "title": "feedparser Gallery",
            "package": "feedparser",
            "port": 4504,
            "description": "feedparser：解析 RSS/Atom 订阅源，统一读取频道元数据与条目字段。",
        },
        taxonomy=[
            {
                "id": "parse",
                "name": "解析订阅",
                "description": "RSS / Atom。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["rss", "RSS"], ["atom", "Atom"]],
            },
            {
                "id": "feed",
                "name": "频道信息",
                "description": "源级元数据。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["meta", "元数据"]],
            },
            {
                "id": "entries",
                "name": "条目处理",
                "description": "字段、时间、正文、批量过滤。",
                "color": "blue",
                "kind": "outcome",
                "groups": [
                    ["fields", "字段"],
                    ["time", "时间"],
                    ["content", "正文"],
                    ["batch", "批量"],
                ],
            },
            {
                "id": "robust",
                "name": "容错",
                "description": "畸形源与 bozo。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["bozo", "bozo"]],
            },
        ],
        versions={
            "python": ">=3.10",
            "as_of": DATE,
            "packages": {"feedparser": "6.0.14"},
            "notes": "案例均用本地字符串，不依赖外网。",
        },
        refs={
            "fp-docs": {
                "title": "feedparser documentation",
                "url": "https://feedparser.readthedocs.io/",
            }
        },
        requirements="feedparser>=6.0\n",
        research_tasks=f"""# TASKS：feedparser
- ✅ RSS/Atom 解析、频道元数据
- ✅ entry 字段/时间/content/过滤
- ✅ bozo 畸形处理
未覆盖：⬜ etag/modified 条件请求、HTML 消毒
调研日期：{DATE}
""",
        research_sources="""# SOURCES：feedparser
- https://feedparser.readthedocs.io/
- https://pypi.org/project/feedparser/
""",
        readme=f"""# feedparser Gallery

`feedparser` 操作案例库。共 **8** 个案例（本地实跑）。

```bash
cd Gallery_Taxonomy/info-knowledge/feedparser
pip install -r requirements.txt
python3 examples/parse_rss_string.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4504
```
""",
        cases=cases,
    )


# ---------------------------------------------------------------------------
# bibtexparser (v2)
# ---------------------------------------------------------------------------


def build_bibtexparser() -> None:
    install = ["pip install bibtexparser>=2"]
    cases = []

    cases.append(
        (
            case(
                id="parse-string-basic",
                domain="parse",
                group="string",
                level="basic",
                title="parse_string 解析 BibTeX 条目",
                goal="把 @article 字符串解析为 Library，读取 key 与字段。",
                summary="解析出 key1/title。",
                sample="key=key1 title=Hello\nPASS",
                install=install,
                run="python examples/parse_string_basic.py",
                explain=[
                    {"target": "parse_string", "text": "bibtexparser 2.x 入口，返回 Library。"},
                    {"target": "entry.key / entry.fields", "text": "引用键与字段集合。"},
                ],
                modify=[{"change": "读 author", "how": "entry['author']。"}],
                limits="v1 API（bibtexparser.loads）与 v2 不兼容。",
                refs=["bib-docs"],
                tags=["parse_string", "Library"],
                related=["parse-file-entries"],
                verification=local_v(),
                packages=["bibtexparser"],
            ),
            textwrap.dedent(
                '''\
                """parse_string 基本解析。"""
                from bibtexparser import parse_string

                BIB = """
                @article{key1,
                  author = {Doe, John},
                  title = {Hello},
                  year = {2020}
                }
                """


                def main() -> None:
                    lib = parse_string(BIB)
                    e = lib.entries[0]
                    title = e["title"]
                    print(f"key={e.key} title={title}")
                    assert e.key == "key1" and title == "Hello"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="parse-file-entries",
                domain="parse",
                group="file",
                level="basic",
                title="parse_file 从 .bib 文件加载书目",
                goal="写入临时 .bib 后用 parse_file 读取全部条目键。",
                summary="读出两个 key。",
                sample="keys=['a', 'b']\nPASS",
                install=install,
                run="python examples/parse_file_entries.py",
                explain=[
                    {"target": "parse_file", "text": "按路径解析 BibTeX 文件。"},
                ],
                modify=[{"change": "指定编码", "how": "按库文档传 encoding 参数（若支持）。"}],
                limits="巨型 .bib 注意内存。",
                refs=["bib-docs"],
                tags=["parse_file"],
                related=["parse-string-basic"],
                verification=local_v(),
                packages=["bibtexparser"],
                files=["（脚本内写临时 fixtures/demo.bib）"],
            ),
            textwrap.dedent(
                '''\
                """parse_file 读取 .bib。"""
                from pathlib import Path
                from bibtexparser import parse_file

                BIB = """
                @article{a, title = {A}, year = {2021}}
                @book{b, title = {B}, year = {2022}}
                """


                def main() -> None:
                    path = Path("fixtures")
                    path.mkdir(exist_ok=True)
                    f = path / "demo.bib"
                    f.write_text(BIB, encoding="utf-8")
                    lib = parse_file(str(f))
                    keys = [e.key for e in lib.entries]
                    print(f"keys={keys}")
                    assert keys == ["a", "b"]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="filter-entry-type",
                domain="query",
                group="filter",
                level="basic",
                title="按 entry_type 过滤 article 条目",
                goal="从混合类型书目中筛出 article。",
                summary="仅保留 article。",
                sample="articles=['x1']\nPASS",
                install=install,
                run="python examples/filter_entry_type.py",
                explain=[
                    {"target": "entry.entry_type", "text": "如 article/book/inproceedings。"},
                ],
                modify=[{"change": "按年份过滤", "how": "int(entry['year']) >= 2020。"}],
                limits="类型大小写通常小写。",
                refs=["bib-docs"],
                tags=["entry_type", "filter"],
                related=["library-add-entry"],
                verification=local_v(),
                packages=["bibtexparser"],
            ),
            textwrap.dedent(
                '''\
                """按类型过滤。"""
                from bibtexparser import parse_string

                BIB = """
                @article{x1, title = {A}, year = {2020}}
                @book{x2, title = {B}, year = {2019}}
                """


                def main() -> None:
                    lib = parse_string(BIB)
                    articles = [e.key for e in lib.entries if e.entry_type == "article"]
                    print(f"articles={articles}")
                    assert articles == ["x1"]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="latex-decode-middleware",
                domain="middleware",
                group="latex",
                level="intermediate",
                title="LatexDecodingMiddleware 解码 LaTeX 字符",
                goal="解析含 \\'{e} 的 title，经中间件解码为 Unicode。",
                summary="title 变为 Café。",
                sample="title=Café\nPASS",
                install=install,
                run="python examples/latex_decode_middleware.py",
                explain=[
                    {"target": "append_middleware", "text": "解析管道中追加中间件。"},
                    {"target": "LatexDecodingMiddleware", "text": "把常见 LaTeX 重音转成 Unicode。"},
                ],
                modify=[{"change": "关闭解码", "how": "不传 middleware，保留原始转义。"}],
                limits="并非覆盖全部 LaTeX 宏。",
                refs=["bib-docs"],
                tags=["middleware", "LaTeX"],
                related=["write-string-roundtrip"],
                verification=local_v(),
                packages=["bibtexparser"],
            ),
            textwrap.dedent(
                r'''
                """LatexDecodingMiddleware。"""
                from bibtexparser import parse_string
                from bibtexparser.middlewares import LatexDecodingMiddleware

                BIB = r"""
                @article{a, title = {Caf\'{e}}}
                """


                def main() -> None:
                    lib = parse_string(BIB, append_middleware=[LatexDecodingMiddleware()])
                    title = lib.entries[0]["title"]
                    print(f"title={title}")
                    assert title == "Café"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="write-string-roundtrip",
                domain="write",
                group="serialize",
                level="basic",
                title="write_string 序列化并回读",
                goal="Library → write_string → parse_string，验证 key 保留。",
                summary="往返后 key 一致。",
                sample="keys=['r1']\nPASS",
                install=install,
                run="python examples/write_string_roundtrip.py",
                explain=[
                    {"target": "write_string", "text": "把 Library 写成 BibTeX 文本。"},
                ],
                modify=[{"change": "write_file", "how": "直接写路径。"}],
                limits="字段顺序/空白可能规范化。",
                refs=["bib-docs"],
                tags=["write_string"],
                related=["parse-string-basic"],
                verification=local_v(),
                packages=["bibtexparser"],
            ),
            textwrap.dedent(
                '''\
                """write_string 往返。"""
                from bibtexparser import parse_string, write_string

                BIB = "@article{r1, title = {Round}, year = {2023}}"


                def main() -> None:
                    lib = parse_string(BIB)
                    text = write_string(lib)
                    lib2 = parse_string(text)
                    keys = [e.key for e in lib2.entries]
                    print(f"keys={keys}")
                    assert keys == ["r1"]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="library-add-entry",
                domain="write",
                group="mutate",
                level="intermediate",
                title="向 Library 添加新 Entry 字段",
                goal="用 Entry/Field 构造条目并加入 Library，再序列化。",
                summary="新条目出现在输出中。",
                sample="keys 含 new1\nPASS",
                install=install,
                run="python examples/library_add_entry.py",
                explain=[
                    {"target": "Entry / Field", "text": "bibtexparser.model 中的数据模型。"},
                    {"target": "library.add", "text": "注册新块（条目/字符串/导言）。"},
                ],
                modify=[{"change": "改字段值", "how": "替换 Field 或赋值 entry[\"title\"]。"}],
                limits="重复 key 行为取决于库版本策略。",
                refs=["bib-docs"],
                tags=["Entry", "Field", "Library"],
                related=["filter-entry-type"],
                verification=local_v(),
                packages=["bibtexparser"],
            ),
            textwrap.dedent(
                '''\
                """Library 添加 Entry。"""
                from bibtexparser import write_string
                from bibtexparser.library import Library
                from bibtexparser.model import Entry, Field


                def main() -> None:
                    lib = Library()
                    entry = Entry(
                        entry_type="article",
                        key="new1",
                        fields=[
                            Field(key="title", value="新文"),
                            Field(key="year", value="2024"),
                        ],
                    )
                    lib.add(entry)
                    text = write_string(lib)
                    print(text)
                    assert "new1" in text and "新文" in text
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="custom-field-access",
                domain="query",
                group="fields",
                level="basic",
                title="读取自定义字段 doi 与 url",
                goal="解析含 doi/url 的条目并用字典式访问取值。",
                summary="读出 doi。",
                sample="doi=10.1000/xyz\nPASS",
                install=install,
                run="python examples/custom_field_access.py",
                explain=[
                    {"target": "entry['doi']", "text": "字段名大小写按 BibTeX 源为准（常小写）。"},
                ],
                modify=[{"change": "缺省字段", "how": "用 entry.fields_dict.get('doi')。"}],
                limits="未知字段不会自动校验格式。",
                refs=["bib-docs"],
                tags=["doi", "fields"],
                related=["filter-entry-type"],
                verification=local_v(),
                packages=["bibtexparser"],
            ),
            textwrap.dedent(
                '''\
                """自定义字段访问。"""
                from bibtexparser import parse_string

                BIB = """
                @article{d1,
                  title = {Doi Paper},
                  doi = {10.1000/xyz},
                  url = {https://doi.org/10.1000/xyz}
                }
                """


                def main() -> None:
                    e = parse_string(BIB).entries[0]
                    print(f"doi={e['doi']}")
                    print(f"url={e['url']}")
                    assert e["doi"] == "10.1000/xyz"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="entries-dict-lookup",
                domain="query",
                group="index",
                level="intermediate",
                title="用 entries_dict 按 key 索引条目",
                goal="通过 Library.entries_dict 按引用键 O(1) 查找。",
                summary="按键取到 title。",
                sample="title=Indexed\nPASS",
                install=install,
                run="python examples/entries_dict_lookup.py",
                explain=[
                    {"target": "entries_dict", "text": "key → Entry 映射。"},
                ],
                modify=[{"change": "检查缺失", "how": "key in lib.entries_dict。"}],
                limits="重复 key 时后者可能覆盖，需在入库前检测。",
                refs=["bib-docs"],
                tags=["entries_dict"],
                related=["library-add-entry"],
                verification=local_v(),
                packages=["bibtexparser"],
            ),
            textwrap.dedent(
                '''\
                """entries_dict 索引。"""
                from bibtexparser import parse_string

                BIB = """
                @article{k9, title = {Indexed}, year = {2021}}
                @article{k8, title = {Other}, year = {2020}}
                """


                def main() -> None:
                    lib = parse_string(BIB)
                    e = lib.entries_dict["k9"]
                    print(f"title={e['title']}")
                    assert e["title"] == "Indexed"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    emit_package(
        "bibtexparser",
        meta={
            "title": "bibtexparser Gallery",
            "package": "bibtexparser",
            "port": 4505,
            "description": "bibtexparser：解析与写出 BibTeX 书目，支持中间件解码与 Library 编辑。",
        },
        taxonomy=[
            {
                "id": "parse",
                "name": "解析",
                "description": "字符串与文件。",
                "color": "amber",
                "kind": "outcome",
                "groups": [["string", "字符串"], ["file", "文件"]],
            },
            {
                "id": "query",
                "name": "查询",
                "description": "过滤、字段、索引。",
                "color": "mint",
                "kind": "outcome",
                "groups": [["filter", "过滤"], ["fields", "字段"], ["index", "索引"]],
            },
            {
                "id": "middleware",
                "name": "中间件",
                "description": "LaTeX 解码等。",
                "color": "blue",
                "kind": "outcome",
                "groups": [["latex", "LaTeX"]],
            },
            {
                "id": "write",
                "name": "写出与编辑",
                "description": "序列化与增删条目。",
                "color": "rose",
                "kind": "outcome",
                "groups": [["serialize", "序列化"], ["mutate", "编辑"]],
            },
        ],
        versions={
            "python": ">=3.10",
            "as_of": DATE,
            "packages": {"bibtexparser": "2.1.0"},
            "notes": "本库按 2.x API（parse_string/Library）；与 1.x loads 不同。",
        },
        refs={
            "bib-docs": {
                "title": "bibtexparser documentation",
                "url": "https://bibtexparser.readthedocs.io/",
            }
        },
        requirements="bibtexparser>=2.0\n",
        research_tasks=f"""# TASKS：bibtexparser
- ✅ parse_string/file、过滤、字段、entries_dict
- ✅ LatexDecodingMiddleware、write_string、Library.add
未覆盖：⬜ 交叉引用解析、自定义 splitter 细节
调研日期：{DATE}
""",
        research_sources="""# SOURCES：bibtexparser
- https://bibtexparser.readthedocs.io/
- https://pypi.org/project/bibtexparser/
""",
        readme=f"""# bibtexparser Gallery

`bibtexparser`（2.x）操作案例库。共 **8** 个案例（本地实跑）。

```bash
cd Gallery_Taxonomy/info-knowledge/bibtexparser
pip install -r requirements.txt
python3 examples/parse_string_basic.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4505
```
""",
        cases=cases,
    )


# ---------------------------------------------------------------------------
# warcio
# ---------------------------------------------------------------------------


def build_warcio() -> None:
    install = ["pip install warcio"]
    cases = []

    cases.append(
        (
            case(
                id="write-warc-response",
                domain="write",
                group="response",
                level="basic",
                title="写入一条 WARC response 记录",
                goal="用 WARCWriter 创建带 HTTP 头的 response 记录并写入缓冲。",
                summary="缓冲中含 WARC/1.0 与目标 URI。",
                sample="has_warc=True uri=http://example.com/\nPASS",
                install=install,
                run="python examples/write_warc_response.py",
                explain=[
                    {"target": "WARCWriter.create_warc_record", "text": "构造指定类型记录。"},
                    {"target": "StatusAndHeaders", "text": "封装 HTTP 状态行与头部。"},
                ],
                modify=[{"change": "gzip=True", "how": "写 gzip 容器 WARC。"}],
                limits="本例写内存缓冲；生产写文件对象。",
                refs=["warcio-docs"],
                tags=["WARCWriter", "response"],
                related=["iterate-warc-records"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """写入 WARC response。"""
                from io import BytesIO
                from warcio.warcwriter import WARCWriter
                from warcio.statusandheaders import StatusAndHeaders


                def main() -> None:
                    buf = BytesIO()
                    writer = WARCWriter(buf, gzip=False)
                    http = StatusAndHeaders(
                        "200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0"
                    )
                    record = writer.create_warc_record(
                        "http://example.com/",
                        "response",
                        payload=BytesIO(b"hello"),
                        http_headers=http,
                    )
                    writer.write_record(record)
                    raw = buf.getvalue()
                    print(f"has_warc={b'WARC/1.0' in raw}")
                    print(f"uri_ok={b'http://example.com/' in raw}")
                    assert b"WARC/1.0" in raw and b"hello" in raw
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="iterate-warc-records",
                domain="read",
                group="iterate",
                level="basic",
                title="ArchiveIterator 遍历 WARC 记录",
                goal="写入后再用 ArchiveIterator 读出 rec_type 与 URI。",
                summary="读到一条 response。",
                sample="types=['response']\nPASS",
                install=install,
                run="python examples/iterate_warc_records.py",
                explain=[
                    {"target": "ArchiveIterator", "text": "流式迭代 WARC/ARC 记录。"},
                    {"target": "rec_headers", "text": "WARC 头；HTTP 头见 http_headers。"},
                ],
                modify=[{"change": "读文件", "how": "open(path,'rb') 传入迭代器。"}],
                limits="迭代是一次性流，需重新打开文件再扫。",
                refs=["warcio-docs"],
                tags=["ArchiveIterator"],
                related=["write-warc-response"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """遍历 WARC 记录。"""
                from io import BytesIO
                from warcio.archiveiterator import ArchiveIterator
                from warcio.warcwriter import WARCWriter
                from warcio.statusandheaders import StatusAndHeaders


                def build() -> bytes:
                    buf = BytesIO()
                    w = WARCWriter(buf, gzip=False)
                    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
                    rec = w.create_warc_record(
                        "http://example.com/a", "response", payload=BytesIO(b"A"), http_headers=http
                    )
                    w.write_record(rec)
                    return buf.getvalue()


                def main() -> None:
                    types = []
                    for rec in ArchiveIterator(BytesIO(build())):
                        types.append(rec.rec_type)
                        print(rec.rec_headers.get_header("WARC-Target-URI"))
                    print(f"types={types}")
                    assert types == ["response"]
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="filter-response-only",
                domain="read",
                group="filter",
                level="basic",
                title="过滤只保留 response 类型记录",
                goal="在含 warcinfo 与 response 的流中筛出 response。",
                summary="过滤后仅 response。",
                sample="n_response=1\nPASS",
                install=install,
                run="python examples/filter_response_only.py",
                explain=[
                    {"target": "rec.rec_type", "text": "warcinfo/response/request/resource/..."},
                ],
                modify=[{"change": "按 URI 前缀", "how": "检查 WARC-Target-URI。"}],
                limits="request/response 配对需额外关联 WARC-Concurrent-To。",
                refs=["warcio-docs"],
                tags=["filter", "response"],
                related=["iterate-warc-records"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """过滤 response。"""
                from io import BytesIO
                from warcio.archiveiterator import ArchiveIterator
                from warcio.warcwriter import WARCWriter
                from warcio.statusandheaders import StatusAndHeaders


                def build() -> bytes:
                    buf = BytesIO()
                    w = WARCWriter(buf, gzip=False)
                    info = w.create_warc_record("urn:warc:info", "warcinfo", payload=BytesIO(b"k:v\\n"))
                    w.write_record(info)
                    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
                    resp = w.create_warc_record(
                        "http://example.com/", "response", payload=BytesIO(b"body"), http_headers=http
                    )
                    w.write_record(resp)
                    return buf.getvalue()


                def main() -> None:
                    n = sum(1 for r in ArchiveIterator(BytesIO(build())) if r.rec_type == "response")
                    print(f"n_response={n}")
                    assert n == 1
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="extract-http-payload",
                domain="read",
                group="payload",
                level="intermediate",
                title="提取 response 的 HTTP 负载字节",
                goal="从记录 content_stream 读取正文，并查看 http_headers 状态。",
                summary="正文为 payload-ok。",
                sample="body=payload-ok status=200 OK\nPASS",
                install=install,
                run="python examples/extract_http_payload.py",
                explain=[
                    {"target": "content_stream()", "text": "返回负载流（已处理压缩传输时依实现）。"},
                    {"target": "http_headers", "text": "解析出的 HTTP 头对象。"},
                ],
                modify=[{"change": "写到文件", "how": "shutil.copyfileobj(stream, f)。"}],
                limits="分块编码等边界需结合记录头。",
                refs=["warcio-docs"],
                tags=["payload", "http_headers"],
                related=["filter-response-only"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """提取 HTTP 负载。"""
                from io import BytesIO
                from warcio.archiveiterator import ArchiveIterator
                from warcio.warcwriter import WARCWriter
                from warcio.statusandheaders import StatusAndHeaders


                def build() -> bytes:
                    buf = BytesIO()
                    w = WARCWriter(buf, gzip=False)
                    http = StatusAndHeaders(
                        "200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0"
                    )
                    rec = w.create_warc_record(
                        "http://example.com/p",
                        "response",
                        payload=BytesIO(b"payload-ok"),
                        http_headers=http,
                    )
                    w.write_record(rec)
                    return buf.getvalue()


                def main() -> None:
                    rec = next(ArchiveIterator(BytesIO(build())))
                    body = rec.content_stream().read().decode("utf-8")
                    status = rec.http_headers.get_statuscode() if rec.http_headers else None
                    print(f"body={body} status={status}")
                    assert body == "payload-ok"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="write-warcinfo",
                domain="write",
                group="warcinfo",
                level="basic",
                title="写入 warcinfo 元数据记录",
                goal="创建 warcinfo 记录描述采集软件与格式，再读回类型。",
                summary="首条为 warcinfo。",
                sample="type=warcinfo\nPASS",
                install=install,
                run="python examples/write_warcinfo.py",
                explain=[
                    {"target": "rec_type='warcinfo'", "text": "存放档案级元数据。"},
                ],
                modify=[{"change": "加更多字段", "how": "payload 使用 warc-fields 文本。"}],
                limits="warcinfo 通常位于文件开头约定。",
                refs=["warcio-docs"],
                tags=["warcinfo"],
                related=["write-warc-response"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """写入 warcinfo。"""
                from io import BytesIO
                from warcio.archiveiterator import ArchiveIterator
                from warcio.warcwriter import WARCWriter


                def main() -> None:
                    buf = BytesIO()
                    w = WARCWriter(buf, gzip=False)
                    payload = BytesIO(b"software: gallery-demo\\nformat: WARC File Format 1.0\\n")
                    rec = w.create_warc_record("urn:uuid:warcinfo", "warcinfo", payload=payload)
                    w.write_record(rec)
                    first = next(ArchiveIterator(BytesIO(buf.getvalue())))
                    print(f"type={first.rec_type}")
                    assert first.rec_type == "warcinfo"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="gzip-warc-roundtrip",
                domain="write",
                group="gzip",
                level="intermediate",
                title="gzip WARC 写入并读回",
                goal="WARCWriter(gzip=True) 写出后用 ArchiveIterator 透明解压读取。",
                summary="读回正文。",
                sample="body=gz-ok\nPASS",
                install=install,
                run="python examples/gzip_warc_roundtrip.py",
                explain=[
                    {"target": "gzip=True", "text": "每条记录独立 gzip member 的常见 WARC.GZ 布局。"},
                ],
                modify=[{"change": "写到 .warc.gz 文件", "how": "open(path,'wb')。"}],
                limits="与某些工具的串联 gzip 布局可能不同。",
                refs=["warcio-docs"],
                tags=["gzip", "warc.gz"],
                related=["write-warc-response"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """gzip WARC 往返。"""
                from io import BytesIO
                from warcio.archiveiterator import ArchiveIterator
                from warcio.warcwriter import WARCWriter
                from warcio.statusandheaders import StatusAndHeaders


                def main() -> None:
                    buf = BytesIO()
                    w = WARCWriter(buf, gzip=True)
                    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
                    rec = w.create_warc_record(
                        "http://example.com/gz",
                        "response",
                        payload=BytesIO(b"gz-ok"),
                        http_headers=http,
                    )
                    w.write_record(rec)
                    out = next(ArchiveIterator(BytesIO(buf.getvalue())))
                    body = out.content_stream().read().decode()
                    print(f"body={body}")
                    assert body == "gz-ok"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="record-warc-headers",
                domain="read",
                group="headers",
                level="basic",
                title="读取 WARC-Type 与 WARC-Date 头",
                goal="从 rec_headers 取出标准 WARC 头字段。",
                summary="类型与日期头存在。",
                sample="warc_type=response has_date=True\nPASS",
                install=install,
                run="python examples/record_warc_headers.py",
                explain=[
                    {"target": "get_header(name)", "text": "大小写不敏感读取 WARC 头。"},
                ],
                modify=[{"change": "读 Record-ID", "how": "WARC-Record-ID。"}],
                limits="自定义头需写入时自行添加。",
                refs=["warcio-docs"],
                tags=["WARC-headers"],
                related=["iterate-warc-records"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """读取 WARC 头。"""
                from io import BytesIO
                from warcio.archiveiterator import ArchiveIterator
                from warcio.warcwriter import WARCWriter
                from warcio.statusandheaders import StatusAndHeaders


                def main() -> None:
                    buf = BytesIO()
                    w = WARCWriter(buf, gzip=False)
                    http = StatusAndHeaders("200 OK", [("Content-Type", "text/plain")], protocol="HTTP/1.0")
                    w.write_record(
                        w.create_warc_record(
                            "http://example.com/h",
                            "response",
                            payload=BytesIO(b"x"),
                            http_headers=http,
                        )
                    )
                    rec = next(ArchiveIterator(BytesIO(buf.getvalue())))
                    warc_type = rec.rec_headers.get_header("WARC-Type")
                    has_date = bool(rec.rec_headers.get_header("WARC-Date"))
                    print(f"warc_type={warc_type} has_date={has_date}")
                    assert warc_type == "response" and has_date
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    cases.append(
        (
            case(
                id="write-resource-record",
                domain="write",
                group="resource",
                level="intermediate",
                title="写入 resource 类型记录保存原始载荷",
                goal="不附 HTTP 头，直接以 resource 类型归档字节载荷。",
                summary="读回 resource 正文。",
                sample="type=resource body=raw-bytes\nPASS",
                install=install,
                run="python examples/write_resource_record.py",
                explain=[
                    {"target": "rec_type='resource'", "text": "适合非 HTTP 封装的原始对象。"},
                ],
                modify=[{"change": "改 URI scheme", "how": "使用 urn: 或 file: 标识。"}],
                limits="与 response 不同，通常无 http_headers。",
                refs=["warcio-docs"],
                tags=["resource"],
                related=["write-warc-response"],
                verification=local_v(),
                packages=["warcio"],
            ),
            textwrap.dedent(
                '''\
                """写入 resource 记录。"""
                from io import BytesIO
                from warcio.archiveiterator import ArchiveIterator
                from warcio.warcwriter import WARCWriter


                def main() -> None:
                    buf = BytesIO()
                    w = WARCWriter(buf, gzip=False)
                    rec = w.create_warc_record(
                        "urn:ex:obj", "resource", payload=BytesIO(b"raw-bytes")
                    )
                    w.write_record(rec)
                    out = next(ArchiveIterator(BytesIO(buf.getvalue())))
                    body = out.content_stream().read().decode()
                    print(f"type={out.rec_type} body={body}")
                    assert out.rec_type == "resource" and body == "raw-bytes"
                    print("PASS")


                if __name__ == "__main__":
                    main()
                '''
            ),
        )
    )

    emit_package(
        "warcio",
        meta={
            "title": "warcio Gallery",
            "package": "warcio",
            "port": 4506,
            "description": "warcio：读写 WARC/WARC.GZ 网络档案，遍历记录并提取 HTTP 负载。",
        },
        taxonomy=[
            {
                "id": "write",
                "name": "写入档案",
                "description": "response / warcinfo / resource / gzip。",
                "color": "amber",
                "kind": "outcome",
                "groups": [
                    ["response", "response"],
                    ["warcinfo", "warcinfo"],
                    ["resource", "resource"],
                    ["gzip", "gzip"],
                ],
            },
            {
                "id": "read",
                "name": "读取档案",
                "description": "遍历、过滤、负载与头字段。",
                "color": "mint",
                "kind": "outcome",
                "groups": [
                    ["iterate", "遍历"],
                    ["filter", "过滤"],
                    ["payload", "负载"],
                    ["headers", "WARC 头"],
                ],
            },
        ],
        versions={
            "python": ">=3.10",
            "as_of": DATE,
            "packages": {"warcio": "installed"},
            "notes": "案例使用内存 BytesIO，不依赖外网。",
        },
        refs={
            "warcio-docs": {
                "title": "warcio on GitHub",
                "url": "https://github.com/webrecorder/warcio",
            }
        },
        requirements="warcio>=1.7\n",
        research_tasks=f"""# TASKS：warcio
- ✅ 写 response/warcinfo/resource、gzip
- ✅ ArchiveIterator 遍历/过滤/负载/头
未覆盖：⬜ revisit、ARC 转换、CLI warcio
调研日期：{DATE}
""",
        research_sources="""# SOURCES：warcio
- https://github.com/webrecorder/warcio
- https://iipc.github.io/warc-specifications/
""",
        readme=f"""# warcio Gallery

`warcio` 操作案例库。共 **8** 个案例（本地实跑）。

```bash
cd Gallery_Taxonomy/info-knowledge/warcio
pip install -r requirements.txt
python3 examples/write_warc_response.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4506
```
""",
        cases=cases,
    )


def main() -> None:
    build_bs4()
    build_pytesseract()
    build_lts()
    build_feedparser()
    build_bibtexparser()
    build_warcio()
    print("generated all galleries")


if __name__ == "__main__":
    main()

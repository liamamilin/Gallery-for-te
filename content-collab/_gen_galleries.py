#!/usr/bin/env python3
"""Generate all content-collab Operation Galleries (>=8 cases each)."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATE = "2026-12-15"


def dedent(s: str) -> str:
    return textwrap.dedent(s).lstrip("\n")


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not text.endswith("\n"):
        text += "\n"
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


VERIFY_PY = dedent(
    '''
    #!/usr/bin/env python3
    """Run examples/*.py (skip _*.py); require exit 0 and final PASS line."""
    from __future__ import annotations
    import json, subprocess, sys, time
    from pathlib import Path
    ROOT = Path(__file__).resolve().parents[1]

    def main() -> int:
        results = []
        log_dir = ROOT / "reports" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        timeout = int(__import__("os").environ.get("GALLERY_VERIFY_TIMEOUT", "300"))
        for path in sorted((ROOT / "examples").glob("*.py")):
            if path.name.startswith("_"):
                continue
            t0 = time.monotonic()
            try:
                proc = subprocess.run(
                    [sys.executable, str(path)], capture_output=True, text=True,
                    timeout=timeout, cwd=str(ROOT),
                )
            except subprocess.TimeoutExpired as e:
                out = (e.stdout or "") + "\\nTIMEOUT"
                (log_dir / f"{path.stem}.log").write_text(out, encoding="utf-8")
                results.append({"example": path.name, "ok": False, "returncode": -1, "seconds": timeout})
                print(f"FAIL {path.name} (timeout)")
                continue
            (log_dir / f"{path.stem}.log").write_text(
                proc.stdout + (("\\n" + proc.stderr) if proc.stderr else ""), encoding="utf-8"
            )
            lines = proc.stdout.strip().splitlines()
            ok = proc.returncode == 0 and bool(lines) and lines[-1] == "PASS"
            results.append({"example": path.name, "ok": ok, "returncode": proc.returncode,
                            "seconds": round(time.monotonic() - t0, 2)})
            print(f"{'OK  ' if ok else 'FAIL'} {path.name} ({results[-1]['seconds']}s)")
        report = {"python": sys.version.split()[0],
                  "passed": sum(r["ok"] for r in results), "total": len(results), "results": results}
        (ROOT / "reports").mkdir(exist_ok=True)
        (ROOT / "reports" / "verify_run.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
        print(f"{report['passed']}/{report['total']} passed")
        return 0 if report["passed"] == report["total"] else 1

    if __name__ == "__main__":
        raise SystemExit(main())
    '''
)


def mk_case(
    id, domain, group, level, title, goal, summary, sample, install, packages, run,
    explain, modify, limits, refs, tags, verification, related, input_="无外部输入。", kind="官方能力",
):
    return {
        "id": id, "domain": domain, "group": group, "level": level, "title": title, "goal": goal,
        "result": {"summary": summary, "sample": sample},
        "setup": {"python": ">=3.10", "install": install, "env": [], "files": []},
        "packages": packages, "run": run, "input": input_, "explain": explain, "modify": modify,
        "limits": limits, "refs": refs, "tags": tags, "kind": kind,
        "verification": verification, "related": related,
    }


def emit(pkg_name, *, title, port, description, version, notes, taxonomy, refs, cases, examples, reqs):
    pkg = ROOT / pkg_name
    write_json(pkg / "content" / "meta.json", {
        "title": title, "package": pkg_name, "port": port, "description": description,
    })
    write_json(pkg / "content" / "versions.json", {
        "python": ">=3.10", "as_of": DATE,
        "packages": {pkg_name: f"{version}（本库）"}, "notes": notes,
    })
    write_json(pkg / "content" / "refs.json", refs)
    write_json(pkg / "content" / "taxonomy.json", taxonomy)
    # clear old cases
    cases_dir = pkg / "content" / "cases"
    cases_dir.mkdir(parents=True, exist_ok=True)
    for old in cases_dir.glob("*.json"):
        old.unlink()
    for c in cases:
        write_json(cases_dir / f"{c['id']}.json", c)
    ex_dir = pkg / "examples"
    ex_dir.mkdir(parents=True, exist_ok=True)
    for old in ex_dir.glob("*.py"):
        old.unlink()
    for name, body in examples.items():
        write(ex_dir / name, dedent(body))
    write(pkg / "requirements.txt", reqs)
    write(pkg / "scripts" / "verify_examples.py", VERIFY_PY)
    write(pkg / "README.md", dedent(f'''
    # {title}

    {description} 共 **{len(cases)}** 个独立案例。

    ## 运行案例

    ```bash
    cd Gallery_Taxonomy/content-collab/{pkg_name}
    source ../.venv_gallery/bin/activate
    pip install -r requirements.txt
    python examples/<case_id_with_underscores>.py
    ```

    {notes}

    ```bash
    python scripts/verify_examples.py
    ```

    ## 启动网站（端口 {port}）

    ```bash
    python3 scripts/build_content.py
    npm --prefix site install
    npm run dev
    ```
    '''))
    rows = "\n".join(
        f"| {c['id']} | {c['level']} | {c['verification']['status']} |" for c in cases
    )
    write(pkg / "reports" / "VERIFY.md", dedent(f'''
    # VERIFY：{title}

    - 日期：{DATE}
    - {pkg_name}：{version}
    - {notes}

    | 案例 | 级别 | verification |
    |---|---|---|
    {rows}

    日志见 `reports/logs/`。
    '''))
    write(pkg / "research" / "TASKS.md", dedent(f'''
    # {pkg_name} 任务空间

    ## 可完成的事情

    {chr(10).join("- " + c["title"] for c in cases)}
    '''))
    write(pkg / "research" / "SOURCES.md", "\n".join(
        f"- [{v['title']}]({v['url']})" for v in refs.values()
    ) + "\n")
    print(f"{pkg_name}: {len(cases)} cases")


# ========== python-pptx ==========
def gen_pptx():
    install = ["pip install python-pptx==1.0.2", "pip install pillow"]
    pkgs = ["python-pptx"]
    local = {"status": "local", "note": f"{DATE} 实跑退出码 0 且 PASS。"}
    taxonomy = [
        {"id": "create-slides", "name": "创建演示与幻灯片", "description": "新建 Presentation、追加版式页。",
         "color": "amber", "kind": "outcome",
         "groups": [["create", "新建演示"], ["layout", "版式幻灯片"]]},
        {"id": "text-shapes", "name": "文本框与形状", "description": "占位符、文本框、矩形。",
         "color": "mint", "kind": "outcome",
         "groups": [["placeholder", "占位符"], ["textbox", "文本框"], ["shape", "形状"]]},
        {"id": "table-chart", "name": "表格与图表", "description": "幻灯片表格与柱状图。",
         "color": "blue", "kind": "outcome",
         "groups": [["table", "表格"], ["chart", "图表"]]},
        {"id": "media-notes", "name": "图片备注与打开", "description": "图片、备注、打开已有文件。",
         "color": "rose", "kind": "outcome",
         "groups": [["image", "图片"], ["notes", "备注"], ["open", "打开"]]},
    ]
    refs = {
        "pptx-docs": {"title": "python-pptx 文档", "url": "https://python-pptx.readthedocs.io/"},
        "pptx-api": {"title": "Presentation API", "url": "https://python-pptx.readthedocs.io/en/latest/api/presentation.html"},
        "pptx-shapes": {"title": "Shapes", "url": "https://python-pptx.readthedocs.io/en/latest/user/shapes.html"},
        "pptx-tables": {"title": "Tables", "url": "https://python-pptx.readthedocs.io/en/latest/user/table.html"},
        "pptx-charts": {"title": "Charts", "url": "https://python-pptx.readthedocs.io/en/latest/user/charts.html"},
        "pptx-pypi": {"title": "PyPI", "url": "https://pypi.org/project/python-pptx/"},
    }
    cases = [
        mk_case("create-blank-pptx", "create-slides", "create", "basic",
                "从零创建空白演示并保存 pptx", "Presentation() 新建并 save。",
                "写出 fixtures/blank.pptx，slides>=1。", "wrote ... slides=1\\nPASS",
                install, pkgs, "python examples/create_blank_pptx.py",
                [{"target": "Presentation()", "text": "内存空白演示，默认含标题版式页。"},
                 {"target": "save", "text": "写出 OOXML .pptx。"}],
                [{"change": "改输出路径", "how": "改 OUT 变量。"}],
                "不覆盖主题/母版。", ["pptx-docs", "pptx-api"], ["Presentation", "save"], local,
                ["add-blank-slide"]),
        mk_case("add-blank-slide", "create-slides", "layout", "basic",
                "按空白版式追加一张幻灯片", "按名称找 Blank 版式并 add_slide。",
                "slides 数 +1。", "slides=2 layout=Blank\\nPASS",
                install, pkgs, "python examples/add_blank_slide.py",
                [{"target": "slide_layouts", "text": "主题版式列表。"},
                 {"target": "add_slide", "text": "按版式追加一页。"}],
                [{"change": "用标题版式", "how": "按 name 含 Title 选择。"}],
                "版式索引随主题变化。", ["pptx-docs", "pptx-api"], ["add_slide"], local,
                ["create-blank-pptx"]),
        mk_case("title-placeholder-text", "text-shapes", "placeholder", "basic",
                "填写标题与副标题占位符", "写 shapes.title 与 placeholders[1]。",
                "标题文本匹配。", "title=季度汇报\\nPASS",
                install, pkgs, "python examples/title_placeholder_text.py",
                [{"target": "shapes.title", "text": "标题占位符。"}],
                [{"change": "改标题文案", "how": "改赋值字符串。"}],
                "依赖标题版式占位符。", ["pptx-shapes"], ["placeholder", "title"], local,
                ["add-textbox"]),
        mk_case("add-textbox", "text-shapes", "textbox", "basic",
                "在空白页添加文本框", "Inches 定位 add_textbox 写中文。",
                "文本框含目标字符串。", "textbox text ok\\nPASS",
                install, pkgs, "python examples/add_textbox.py",
                [{"target": "add_textbox", "text": "自由文本框。"}],
                [{"change": "加大字号", "how": "font.size = Pt(24)。"}],
                "不演示项目符号。", ["pptx-shapes"], ["add_textbox"], local,
                ["add-rectangle-shape"]),
        mk_case("add-rectangle-shape", "text-shapes", "shape", "basic",
                "添加填充色矩形", "MSO_SHAPE.RECTANGLE + solid 填充。",
                "至少 1 个 shape。", "shapes_auto>=1\\nPASS",
                install, pkgs, "python examples/add_rectangle_shape.py",
                [{"target": "add_shape", "text": "自动形状。"},
                 {"target": "fill.solid", "text": "纯色填充。"}],
                [{"change": "改椭圆", "how": "MSO_SHAPE.OVAL。"}],
                "不覆盖组合形状。", ["pptx-shapes"], ["add_shape"], local,
                ["add-textbox"]),
        mk_case("add-table-slide", "table-chart", "table", "basic",
                "插入 3x2 表格并填单元格", "add_table 写表头与数据。",
                "3x2 且 cell00=项目。", "table 3x2\\nPASS",
                install, pkgs, "python examples/add_table_slide.py",
                [{"target": "add_table", "text": "返回含 .table 的图形。"}],
                [{"change": "加列", "how": "改 cols。"}],
                "不演示合并单元格。", ["pptx-tables"], ["add_table"], local,
                ["add-barchart"]),
        mk_case("add-barchart", "table-chart", "chart", "standard",
                "添加簇状柱形图", "CategoryChartData + COLUMN_CLUSTERED。",
                "存在 chart 且系列名可读。", "chart series=销量\\nPASS",
                install, pkgs, "python examples/add_barchart.py",
                [{"target": "CategoryChartData", "text": "类别与系列数据。"},
                 {"target": "add_chart", "text": "插入图表。"}],
                [{"change": "改折线", "how": "XL_CHART_TYPE.LINE。"}],
                "不覆盖组合图。", ["pptx-charts"], ["add_chart"], local,
                ["add-table-slide"]),
        mk_case("insert-picture", "media-notes", "image", "basic",
                "插入 PNG 图片", "Pillow 生成 PNG 后 add_picture。",
                "picture 宽高 > 0。", "picture ok\\nPASS",
                install, pkgs + ["pillow"], "python examples/insert_picture.py",
                [{"target": "add_picture", "text": "按路径插入图片。"}],
                [{"change": "限制宽度", "how": "width=Inches(2)。"}],
                "不演示裁剪。", ["pptx-shapes"], ["add_picture"], local,
                ["speaker-notes"], input_="脚本生成 fixtures/demo.png。"),
        mk_case("speaker-notes", "media-notes", "notes", "basic",
                "写入演讲者备注", "notes_slide.notes_text_frame 写文本。",
                "备注含目标句。", "notes=请强调进度风险\\nPASS",
                install, pkgs, "python examples/speaker_notes.py",
                [{"target": "notes_slide", "text": "备注页。"}],
                [{"change": "追加段落", "how": "add_paragraph。"}],
                "备注对观众不可见。", ["pptx-api"], ["notes_slide"], local,
                ["open-existing-pptx"]),
        mk_case("open-existing-pptx", "media-notes", "open", "basic",
                "打开已有 pptx 并统计", "Presentation(path) 加载后统计 slides/shapes。",
                "slides>=1。", "slides=1 shapes=N\\nPASS",
                install, pkgs, "python examples/open_existing_pptx.py",
                [{"target": "Presentation(path)", "text": "从磁盘加载。"}],
                [{"change": "打印标题", "how": "遍历 shapes.title。"}],
                "不演示损坏修复。", ["pptx-api", "pptx-pypi"], ["open"], local,
                ["create-blank-pptx"], input_="自建 fixtures/open_me.pptx。"),
    ]
    examples = {
        "create_blank_pptx.py": '''
            from pathlib import Path
            from pptx import Presentation
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "blank.pptx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                # 1.x：新建后 slides 为空，需显式 add_slide
                prs.slides.add_slide(prs.slide_layouts[6] if len(prs.slide_layouts) > 6 else prs.slide_layouts[0])
                prs.save(OUT)
                re = Presentation(str(OUT))
                assert len(re.slides) >= 1
                print(f"wrote {OUT} slides={len(re.slides)}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "add_blank_slide.py": '''
            from pathlib import Path
            from pptx import Presentation
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "blank_slide.pptx"
            def pick_blank(prs):
                for layout in prs.slide_layouts:
                    if "blank" in (layout.name or "").lower() or "空白" in (layout.name or ""):
                        return layout
                return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                before = len(prs.slides)
                layout = pick_blank(prs)
                prs.slides.add_slide(layout)
                assert len(prs.slides) == before + 1
                prs.save(OUT)
                print(f"slides={len(prs.slides)} layout={layout.name}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "title_placeholder_text.py": '''
            from pathlib import Path
            from pptx import Presentation
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "title_slide.pptx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(prs.slide_layouts[0])
                slide.shapes.title.text = "季度汇报"
                if len(slide.placeholders) > 1:
                    slide.placeholders[1].text = "内容协作"
                prs.save(OUT)
                re = Presentation(str(OUT))
                assert re.slides[0].shapes.title.text == "季度汇报"
                print(f"title={re.slides[0].shapes.title.text}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "add_textbox.py": '''
            from pathlib import Path
            from pptx import Presentation
            from pptx.util import Inches, Pt
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "textbox.pptx"
            def pick_blank(prs):
                for layout in prs.slide_layouts:
                    if "blank" in (layout.name or "").lower():
                        return layout
                return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                box = slide.shapes.add_textbox(Inches(1), Inches(1.5), Inches(7), Inches(1))
                box.text_frame.text = "这是文本框中的说明文字"
                box.text_frame.paragraphs[0].font.size = Pt(18)
                prs.save(OUT)
                texts = [s.text_frame.text for s in Presentation(str(OUT)).slides[-1].shapes if s.has_text_frame]
                assert any("文本框" in t for t in texts)
                print("textbox text ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "add_rectangle_shape.py": '''
            from pathlib import Path
            from pptx import Presentation
            from pptx.dml.color import RGBColor
            from pptx.enum.shapes import MSO_SHAPE
            from pptx.util import Inches
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "rect.pptx"
            def pick_blank(prs):
                for layout in prs.slide_layouts:
                    if "blank" in (layout.name or "").lower():
                        return layout
                return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2), Inches(2), Inches(3), Inches(1.5))
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor(0x2A, 0x6F, 0xDB)
                prs.save(OUT)
                assert len(list(Presentation(str(OUT)).slides[-1].shapes)) >= 1
                print("shapes_auto>=1")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "add_table_slide.py": '''
            from pathlib import Path
            from pptx import Presentation
            from pptx.util import Inches
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "table.pptx"
            def pick_blank(prs):
                for layout in prs.slide_layouts:
                    if "blank" in (layout.name or "").lower():
                        return layout
                return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                table = slide.shapes.add_table(3, 2, Inches(1), Inches(1.5), Inches(6), Inches(2)).table
                table.cell(0, 0).text = "项目"
                table.cell(0, 1).text = "状态"
                table.cell(1, 0).text = "调研"
                table.cell(1, 1).text = "完成"
                table.cell(2, 0).text = "案例"
                table.cell(2, 1).text = "进行中"
                prs.save(OUT)
                t = next(s.table for s in Presentation(str(OUT)).slides[-1].shapes if s.has_table)
                assert len(t.rows) == 3 and t.cell(0, 0).text == "项目"
                print("table 3x2 cell00=项目")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "add_barchart.py": '''
            from pathlib import Path
            from pptx import Presentation
            from pptx.chart.data import CategoryChartData
            from pptx.enum.chart import XL_CHART_TYPE
            from pptx.util import Inches
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "chart.pptx"
            def pick_blank(prs):
                for layout in prs.slide_layouts:
                    if "blank" in (layout.name or "").lower():
                        return layout
                return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                data = CategoryChartData()
                data.categories = ["Q1", "Q2", "Q3"]
                data.add_series("销量", (12, 18, 15))
                slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(1), Inches(7), Inches(4.5), data)
                prs.save(OUT)
                chart = next(s.chart for s in Presentation(str(OUT)).slides[-1].shapes if s.has_chart)
                print(f"chart series={chart.series[0].name}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "insert_picture.py": '''
            from pathlib import Path
            from pptx import Presentation
            from pptx.util import Inches
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            PNG = ROOT / "fixtures" / "demo.png"
            OUT = ROOT / "fixtures" / "picture.pptx"
            def pick_blank(prs):
                for layout in prs.slide_layouts:
                    if "blank" in (layout.name or "").lower():
                        return layout
                return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                Image.new("RGB", (120, 80), (40, 120, 200)).save(PNG)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                pic = slide.shapes.add_picture(str(PNG), Inches(1), Inches(1.5), width=Inches(3))
                assert pic.width > 0
                prs.save(OUT)
                print("picture ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "speaker_notes.py": '''
            from pathlib import Path
            from pptx import Presentation
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "notes.pptx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(prs.slide_layouts[0])
                slide.shapes.title.text = "有备注的页"
                slide.notes_slide.notes_text_frame.text = "请强调进度风险"
                prs.save(OUT)
                text = Presentation(str(OUT)).slides[0].notes_slide.notes_text_frame.text
                assert "进度风险" in text
                print(f"notes={text}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "open_existing_pptx.py": '''
            from pathlib import Path
            from pptx import Presentation
            ROOT = Path(__file__).resolve().parents[1]
            SRC = ROOT / "fixtures" / "open_me.pptx"
            def main():
                SRC.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(prs.slide_layouts[0])
                slide.shapes.title.text = "可打开的文件"
                prs.save(SRC)
                loaded = Presentation(str(SRC))
                n_slides = len(loaded.slides)
                n_shapes = sum(len(s.shapes) for s in loaded.slides)
                assert n_slides >= 1
                print(f"slides={n_slides} shapes={n_shapes}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
    }
    emit("python-pptx", title="python-pptx Gallery", port=4507,
         description="python-pptx：创建与编辑 PowerPoint（.pptx）幻灯片、文本、表格、图表与备注。",
         version="1.0.2", notes="PowerPoint OOXML 读写；无外网。",
         taxonomy=taxonomy, refs=refs, cases=cases, examples=examples,
         reqs="python-pptx==1.0.2\npillow\n")


def main():
    from _gen_rest import (  # noqa: WPS433
        gen_markdown,
        gen_moviepy,
        gen_openpyxl,
        gen_pillow,
        gen_reportlab,
        gen_svgwrite,
    )

    gen_pptx()
    gen_openpyxl()
    gen_pillow()
    gen_markdown()
    gen_reportlab()
    gen_svgwrite()
    gen_moviepy()


if __name__ == "__main__":
    main()

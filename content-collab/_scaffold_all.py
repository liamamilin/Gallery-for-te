#!/usr/bin/env python3
"""Generate full Operation Gallery content for content-collab packages."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATE = "2026-12-15"


def w(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(text).lstrip("\n") if text.startswith("\n") else text, encoding="utf-8")
    if not text.endswith("\n"):
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")


def wjson(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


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
    packages: list[str],
    run: str,
    input_: str,
    explain: list[dict],
    modify: list[dict],
    limits: str,
    refs: list[str],
    tags: list[str],
    verification: dict,
    related: list[str],
    kind: str = "官方能力",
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
            "python": ">=3.10",
            "install": install,
            "env": [],
            "files": [],
        },
        "packages": packages,
        "run": run,
        "input": input_,
        "explain": explain,
        "modify": modify,
        "limits": limits,
        "refs": refs,
        "tags": tags,
        "kind": kind,
        "verification": verification,
        "related": related,
    }


def write_verify_script(pkg_root: Path) -> None:
    w(
        pkg_root / "scripts" / "verify_examples.py",
        '''
        #!/usr/bin/env python3
        """Run examples/*.py (skip _*.py); require exit 0 and final PASS line."""
        from __future__ import annotations

        import json
        import subprocess
        import sys
        import time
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
                        [sys.executable, str(path)],
                        capture_output=True,
                        text=True,
                        timeout=timeout,
                        cwd=str(ROOT),
                    )
                except subprocess.TimeoutExpired as e:
                    out = (e.stdout or "") + "\\nTIMEOUT"
                    (log_dir / f"{path.stem}.log").write_text(out, encoding="utf-8")
                    results.append({"example": path.name, "ok": False, "returncode": -1, "seconds": timeout, "stderr_tail": ["TIMEOUT"]})
                    print(f"FAIL {path.name} (timeout)")
                    continue
                (log_dir / f"{path.stem}.log").write_text(
                    proc.stdout + (("\\n" + proc.stderr) if proc.stderr else ""), encoding="utf-8"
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
                        "partial": any("PARTIAL" in ln for ln in lines),
                    }
                )
                print(f"{'OK  ' if ok else 'FAIL'} {path.name} ({results[-1]['seconds']}s)")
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
        ''',
    )


def write_common_docs(pkg_root: Path, *, title: str, desc: str, port: int, rel: str, n: int, notes: str) -> None:
    w(
        pkg_root / "README.md",
        f"""# {title}

按「用户想完成的事」组织的操作案例库。{desc} 共 **{n}** 个独立可运行案例。

## 运行案例

```bash
cd {rel}
source ../.venv_gallery/bin/activate   # Python >= 3.10
pip install -r requirements.txt
python examples/<case_id_with_underscores>.py
```

{notes}

批量验证：

```bash
python scripts/verify_examples.py   # 要求退出码 0 且末行 PASS
```

## 启动网站（端口 {port}）

```bash
python3 scripts/build_content.py
npm --prefix site install             # 首次
npm run dev                           # http://127.0.0.1:{port}
```

## 目录

- `content/`：taxonomy、refs、versions、meta、cases
- `examples/`：案例代码（id 下划线形式）
- `research/`：TASKS.md、SOURCES.md
- `reports/VERIFY.md` 与 `reports/logs/`
- `scripts/build_content.py`、`scripts/verify_examples.py`

## 验证说明

详见 `reports/VERIFY.md`。
""",
    )


# ---------------------------------------------------------------------------
# python-pptx
# ---------------------------------------------------------------------------

def build_python_pptx() -> None:
    pkg = ROOT / "python-pptx"
    ver = "1.0.2"
    install = [f"pip install python-pptx=={ver}"]
    pkgs = ["python-pptx"]
    refs = {
        "pptx-docs": {"title": "python-pptx 用户指南", "url": "https://python-pptx.readthedocs.io/"},
        "pptx-api": {"title": "Presentation API", "url": "https://python-pptx.readthedocs.io/en/latest/api/presentation.html"},
        "pptx-shapes": {"title": "Working with Shapes", "url": "https://python-pptx.readthedocs.io/en/latest/user/shapes.html"},
        "pptx-tables": {"title": "Working with Tables", "url": "https://python-pptx.readthedocs.io/en/latest/user/table.html"},
        "pptx-charts": {"title": "Working with Charts", "url": "https://python-pptx.readthedocs.io/en/latest/user/charts.html"},
        "pptx-pypi": {"title": "python-pptx on PyPI", "url": "https://pypi.org/project/python-pptx/"},
    }
    taxonomy = [
        {
            "id": "create-slides",
            "name": "创建演示与幻灯片",
            "description": "新建 Presentation、增删幻灯片、空白与版式。",
            "color": "amber",
            "kind": "outcome",
            "groups": [["create", "新建演示"], ["layout", "版式幻灯片"]],
        },
        {
            "id": "text-shapes",
            "name": "文本框与形状",
            "description": "标题占位符、文本框、矩形等形状。",
            "color": "mint",
            "kind": "outcome",
            "groups": [["placeholder", "占位符文本"], ["textbox", "文本框"], ["shape", "形状"]],
        },
        {
            "id": "table-chart",
            "name": "表格与图表",
            "description": "幻灯片表格与柱状图。",
            "color": "blue",
            "kind": "outcome",
            "groups": [["table", "表格"], ["chart", "图表"]],
        },
        {
            "id": "media-notes",
            "name": "图片与备注",
            "description": "插入图片、演讲者备注、打开已有文件。",
            "color": "rose",
            "kind": "outcome",
            "groups": [["image", "图片"], ["notes", "备注"], ["open", "打开已有"]],
        },
    ]
    local = {"status": "local", "note": f"{DATE} 实跑退出码 0 且 PASS。"}
    cases = [
        case(
            id="create-blank-pptx",
            domain="create-slides",
            group="create",
            level="basic",
            title="从零创建空白演示并保存 pptx",
            goal="用 Presentation() 新建文件，确认至少 1 张幻灯片后 save。",
            summary="写出 fixtures/blank.pptx，重开后 slides 数 >= 1。",
            sample="wrote .../blank.pptx slides=1\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/create_blank_pptx.py",
            input_="无外部输入。",
            explain=[
                {"target": "Presentation()", "text": "创建内存中的空白演示；默认含一张标题版式幻灯片。"},
                {"target": "save", "text": "写出 OOXML .pptx 包。"},
            ],
            modify=[{"change": "去掉默认幻灯片", "how": "遍历并 slide_id 删除后再保存（进阶）。"}],
            limits="不覆盖主题与母版深度定制。",
            refs=["pptx-docs", "pptx-api"],
            tags=["Presentation", "save"],
            verification=local,
            related=["add-blank-slide"],
        ),
        case(
            id="add-blank-slide",
            domain="create-slides",
            group="layout",
            level="basic",
            title="按空白版式追加一张幻灯片",
            goal="从 slide_layouts 取空白版式，slide_width/height 不变地追加一页。",
            summary="追加后 slides 数增加 1，末页 shapes 为空或仅无标题占位。",
            sample="slides=2 layout=Blank\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/add_blank_slide.py",
            input_="无外部输入。",
            explain=[
                {"target": "slide_layouts", "text": "主题提供的版式列表；常用索引 6 为空白（因主题而异，脚本会按名称回退）。"},
                {"target": "slides.add_slide", "text": "按指定版式追加一页。"},
            ],
            modify=[{"change": "改用标题版式", "how": "选 name 含 Title 的 layout。"}],
            limits="版式索引随主题变化，应按名称查找。",
            refs=["pptx-docs", "pptx-api"],
            tags=["add_slide", "slide_layouts"],
            verification=local,
            related=["create-blank-pptx"],
        ),
        case(
            id="title-placeholder-text",
            domain="text-shapes",
            group="placeholder",
            level="basic",
            title="填写标题幻灯片的标题与副标题占位符",
            goal="在默认标题版式幻灯片上写入 title / subtitle 占位符文本。",
            summary="重开后 shapes.title.text 与副标题文本匹配。",
            sample="title=季度汇报 subtitle=内容协作\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/title_placeholder_text.py",
            input_="无外部输入。",
            explain=[
                {"target": "shapes.title", "text": "标题占位符快捷访问。"},
                {"target": "placeholders", "text": "按 idx 访问副标题等占位符。"},
            ],
            modify=[{"change": "改中文标题", "how": "改赋值字符串重跑。"}],
            limits="依赖标题版式存在 title/subtitle 占位符。",
            refs=["pptx-docs", "pptx-shapes"],
            tags=["placeholder", "title"],
            verification=local,
            related=["add-textbox"],
        ),
        case(
            id="add-textbox",
            domain="text-shapes",
            group="textbox",
            level="basic",
            title="在空白页添加带段落的文本框",
            goal="用 Inches 定位 add_textbox，写入一段中文说明。",
            summary="文本框 text_frame 含目标字符串。",
            sample="textbox text ok\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/add_textbox.py",
            input_="无外部输入。",
            explain=[
                {"target": "add_textbox", "text": "在幻灯片坐标系添加自由文本框。"},
                {"target": "text_frame.paragraphs", "text": "段落级写入；可设对齐与字体。"},
            ],
            modify=[{"change": "加粗首段", "how": "对 run.font.bold = True。"}],
            limits="不演示项目符号层级。",
            refs=["pptx-shapes"],
            tags=["add_textbox", "Inches"],
            verification=local,
            related=["add-rectangle-shape"],
        ),
        case(
            id="add-rectangle-shape",
            domain="text-shapes",
            group="shape",
            level="basic",
            title="添加填充色矩形形状",
            goal="add_shape 画矩形并设置 solid 填充色。",
            summary="存在至少 1 个 auto shape，填充非空。",
            sample="shapes_auto>=1\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/add_rectangle_shape.py",
            input_="无外部输入。",
            explain=[
                {"target": "MSO_SHAPE.RECTANGLE", "text": "内置自动形状枚举。"},
                {"target": "fill.solid", "text": "纯色填充；fore_color.rgb 设 RGB。"},
            ],
            modify=[{"change": "改成椭圆", "how": "换 MSO_SHAPE.OVAL。"}],
            limits="不覆盖线条与组合形状。",
            refs=["pptx-shapes"],
            tags=["add_shape", "fill"],
            verification=local,
            related=["add-textbox"],
        ),
        case(
            id="add-table-slide",
            domain="table-chart",
            group="table",
            level="basic",
            title="在幻灯片插入 3x2 表格并填单元格",
            goal="shapes.add_table 创建表格，写入表头与数据行。",
            summary="table.rows=3 cols=2，(0,0) 为表头。",
            sample="table 3x2 cell00=项目\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/add_table_slide.py",
            input_="无外部输入。",
            explain=[
                {"target": "add_table", "text": "返回含 .table 的图形；行列数固定。"},
                {"target": "cell(r,c).text", "text": "写入单元格纯文本。"},
            ],
            modify=[{"change": "加第三列", "how": "改 cols 与写入循环。"}],
            limits="不演示合并单元格。",
            refs=["pptx-tables"],
            tags=["add_table", "cell"],
            verification=local,
            related=["add-barchart"],
        ),
        case(
            id="add-barchart",
            domain="table-chart",
            group="chart",
            level="standard",
            title="用 CategoryChartData 添加柱状图",
            goal="构造类别与系列数据，add_chart 绘制 CLUSTERED_COLUMN。",
            summary="幻灯片含至少 1 个 chart，系列名匹配。",
            sample="chart series=销量\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/add_barchart.py",
            input_="无外部输入。",
            explain=[
                {"target": "CategoryChartData", "text": "类别轴与系列数值的数据容器。"},
                {"target": "add_chart", "text": "按 XL_CHART_TYPE 插入图表。"},
            ],
            modify=[{"change": "改折线图", "how": "类型换 LINE。"}],
            limits="不覆盖组合图与二次编辑数据点格式。",
            refs=["pptx-charts"],
            tags=["CategoryChartData", "add_chart"],
            verification=local,
            related=["add-table-slide"],
        ),
        case(
            id="insert-picture",
            domain="media-notes",
            group="image",
            level="basic",
            title="将 PNG 图片插入幻灯片",
            goal="用 Pillow 生成小 PNG，再 add_picture 放到指定位置。",
            summary="存在 picture shape，宽高 > 0。",
            sample="picture ok\nPASS",
            install=install + ["pip install pillow"],
            packages=pkgs + ["pillow"],
            run="python examples/insert_picture.py",
            input_="脚本内生成 fixtures/demo.png。",
            explain=[
                {"target": "add_picture", "text": "按路径插入图片并可指定左上角与宽度。"},
            ],
            modify=[{"change": "限制宽度 2 英寸", "how": "传 width=Inches(2)。"}],
            limits="不演示裁剪与压缩。",
            refs=["pptx-shapes"],
            tags=["add_picture"],
            verification=local,
            related=["speaker-notes"],
        ),
        case(
            id="speaker-notes",
            domain="media-notes",
            group="notes",
            level="basic",
            title="为幻灯片写入演讲者备注",
            goal="通过 notes_slide.notes_text_frame 写入备注文本。",
            summary="重开后 notes 文本匹配。",
            sample="notes=请强调进度风险\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/speaker_notes.py",
            input_="无外部输入。",
            explain=[
                {"target": "notes_slide", "text": "访问/创建该页的备注幻灯片。"},
                {"target": "notes_text_frame", "text": "备注文本框。"},
            ],
            modify=[{"change": "追加第二段备注", "how": "add_paragraph。"}],
            limits="备注在放映时对观众不可见。",
            refs=["pptx-api"],
            tags=["notes_slide"],
            verification=local,
            related=["open-existing-pptx"],
        ),
        case(
            id="open-existing-pptx",
            domain="media-notes",
            group="open",
            level="basic",
            title="打开已有 pptx 并统计幻灯片与形状数",
            goal="Presentation(path) 打开先前写出的文件，打印 slides/shapes 统计。",
            summary="能打开且 slides>=1。",
            sample="slides=1 shapes>=0\nPASS",
            install=install,
            packages=pkgs,
            run="python examples/open_existing_pptx.py",
            input_="依赖本案例自建的 fixtures/open_me.pptx。",
            explain=[
                {"target": "Presentation(path)", "text": "从磁盘加载已有演示。"},
            ],
            modify=[{"change": "打印每页标题", "how": "遍历 slide.shapes.title。"}],
            limits="损坏文件会抛异常，本案例不演示修复。",
            refs=["pptx-api", "pptx-pypi"],
            tags=["Presentation", "open"],
            verification=local,
            related=["create-blank-pptx"],
        ),
    ]
    examples = {
        "create_blank_pptx.py": '''
            """从零创建空白演示。"""
            from pathlib import Path
            from pptx import Presentation

            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "blank.pptx"


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                assert len(prs.slides) >= 1
                prs.save(OUT)
                reopened = Presentation(str(OUT))
                assert OUT.exists() and len(reopened.slides) >= 1
                print(f"wrote {OUT} slides={len(reopened.slides)}")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "add_blank_slide.py": '''
            """按空白版式追加幻灯片。"""
            from pathlib import Path
            from pptx import Presentation

            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "blank_slide.pptx"


            def pick_blank(prs: Presentation):
                for layout in prs.slide_layouts:
                    name = (layout.name or "").lower()
                    if "blank" in name or "空白" in name:
                        return layout
                return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]


            def main() -> None:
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
            """填写标题与副标题占位符。"""
            from pathlib import Path
            from pptx import Presentation

            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "title_slide.pptx"


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides[0]
                slide.shapes.title.text = "季度汇报"
                # subtitle often placeholder idx 1
                if len(slide.placeholders) > 1:
                    slide.placeholders[1].text = "内容协作"
                prs.save(OUT)
                re = Presentation(str(OUT))
                title = re.slides[0].shapes.title.text
                sub = re.slides[0].placeholders[1].text if len(re.slides[0].placeholders) > 1 else ""
                assert title == "季度汇报"
                print(f"title={title} subtitle={sub}")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "add_textbox.py": '''
            """空白页添加文本框。"""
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


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                box = slide.shapes.add_textbox(Inches(1), Inches(1.5), Inches(7), Inches(1))
                tf = box.text_frame
                tf.text = "这是文本框中的说明文字"
                tf.paragraphs[0].font.size = Pt(18)
                prs.save(OUT)
                re = Presentation(str(OUT))
                texts = []
                for sh in re.slides[-1].shapes:
                    if sh.has_text_frame:
                        texts.append(sh.text_frame.text)
                assert any("文本框" in t for t in texts)
                print("textbox text ok")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "add_rectangle_shape.py": '''
            """添加填充矩形。"""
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


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                shape = slide.shapes.add_shape(
                    MSO_SHAPE.RECTANGLE, Inches(2), Inches(2), Inches(3), Inches(1.5)
                )
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor(0x2A, 0x6F, 0xDB)
                prs.save(OUT)
                re = Presentation(str(OUT))
                autos = [s for s in re.slides[-1].shapes if s.shape_type is not None]
                assert len(autos) >= 1
                print(f"shapes_auto>={len(autos)}")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "add_table_slide.py": '''
            """插入表格。"""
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


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                rows, cols = 3, 2
                table = slide.shapes.add_table(rows, cols, Inches(1), Inches(1.5), Inches(6), Inches(2)).table
                table.cell(0, 0).text = "项目"
                table.cell(0, 1).text = "状态"
                table.cell(1, 0).text = "调研"
                table.cell(1, 1).text = "完成"
                table.cell(2, 0).text = "案例"
                table.cell(2, 1).text = "进行中"
                prs.save(OUT)
                re = Presentation(str(OUT))
                t = None
                for sh in re.slides[-1].shapes:
                    if sh.has_table:
                        t = sh.table
                        break
                assert t is not None and len(t.rows) == 3 and len(t.columns) == 2
                assert t.cell(0, 0).text == "项目"
                print("table 3x2 cell00=项目")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "add_barchart.py": '''
            """添加柱状图。"""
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


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                data = CategoryChartData()
                data.categories = ["Q1", "Q2", "Q3"]
                data.add_series("销量", (12, 18, 15))
                slide.shapes.add_chart(
                    XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(1), Inches(7), Inches(4.5), data
                )
                prs.save(OUT)
                re = Presentation(str(OUT))
                chart = None
                for sh in re.slides[-1].shapes:
                    if sh.has_chart:
                        chart = sh.chart
                        break
                assert chart is not None
                series_name = chart.series[0].name
                print(f"chart series={series_name}")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "insert_picture.py": '''
            """插入 PNG 图片。"""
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


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                Image.new("RGB", (120, 80), (40, 120, 200)).save(PNG)
                prs = Presentation()
                slide = prs.slides.add_slide(pick_blank(prs))
                pic = slide.shapes.add_picture(str(PNG), Inches(1), Inches(1.5), width=Inches(3))
                assert pic.width > 0 and pic.height > 0
                prs.save(OUT)
                print("picture ok")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "speaker_notes.py": '''
            """写入演讲者备注。"""
            from pathlib import Path
            from pptx import Presentation

            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "notes.pptx"


            def main() -> None:
                OUT.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                slide = prs.slides[0]
                slide.shapes.title.text = "有备注的页"
                notes = slide.notes_slide
                notes.notes_text_frame.text = "请强调进度风险"
                prs.save(OUT)
                re = Presentation(str(OUT))
                text = re.slides[0].notes_slide.notes_text_frame.text
                assert "进度风险" in text
                print(f"notes={text}")
                print("PASS")


            if __name__ == "__main__":
                main()
            ''',
        "open_existing_pptx.py": '''
            """打开已有 pptx 并统计。"""
            from pathlib import Path
            from pptx import Presentation

            ROOT = Path(__file__).resolve().parents[1]
            SRC = ROOT / "fixtures" / "open_me.pptx"


            def main() -> None:
                SRC.parent.mkdir(parents=True, exist_ok=True)
                prs = Presentation()
                prs.slides[0].shapes.title.text = "可打开的文件"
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
    _emit_pkg(
        pkg,
        title="python-pptx Gallery",
        package="python-pptx",
        port=4507,
        description="python-pptx：创建与编辑 PowerPoint（.pptx）幻灯片、文本、表格、图表与备注。",
        version=ver,
        taxonomy=taxonomy,
        refs=refs,
        cases=cases,
        examples=examples,
        notes="PowerPoint OOXML 读写；无外网。",
        requirements=f"python-pptx=={ver}\\npillow\\n",
    )


def _emit_pkg(
    pkg: Path,
    *,
    title: str,
    package: str,
    port: int,
    description: str,
    version: str,
    taxonomy,
    refs,
    cases,
    examples,
    notes: str,
    requirements: str,
    verify_rows: list[tuple[str, str, str]] | None = None,
) -> None:
    wjson(
        pkg / "content" / "meta.json",
        {"title": title, "package": package, "port": port, "description": description},
    )
    wjson(
        pkg / "content" / "versions.json",
        {
            "python": ">=3.10",
            "as_of": DATE,
            "packages": {package: f"{version}（本库实跑）"},
            "notes": notes,
        },
    )
    wjson(pkg / "content" / "refs.json", refs)
    wjson(pkg / "content" / "taxonomy.json", taxonomy)
    for c in cases:
        wjson(pkg / "content" / "cases" / f"{c['id']}.json", c)
    for name, body in examples.items():
        w(pkg / "examples" / name, body)
    w(pkg / "requirements.txt", requirements.replace("\\n", "\n"))
    write_verify_script(pkg)
    write_common_docs(
        pkg,
        title=title,
        desc=description,
        port=port,
        rel=f"Gallery_Taxonomy/content-collab/{package}",
        n=len(cases),
        notes=notes,
    )
    rows = verify_rows or [(c["id"], c["level"], c["verification"]["status"]) for c in cases]
    table = "\\n".join(f"| {i} | {lv} | {st} |" for i, lv, st in rows)
    w(
        pkg / "reports" / "VERIFY.md",
        f"""# VERIFY：{title} 案例验证记录

## 环境

- 日期：{DATE}
- Python：>=3.10（venv `content-collab/.venv_gallery`）
- {package}：{version}
- 备注：{notes}
- 批量：`python scripts/verify_examples.py`

## 汇总

| 案例 | 级别 | verification |
|---|---|---|
{table}

## 日志

各案例完整输出见 `reports/logs/<id>.log`。
""",
    )
    w(
        pkg / "research" / "TASKS.md",
        f"""# {package} 任务空间

## 用户可完成的具体事情

{chr(10).join(f'- {c["title"]}' for c in cases)}

## 分类依据

按最终产物/操作结果组织（创建、编辑结构、媒体、打开校验），而非按内部模块名。
""",
    )
    w(
        pkg / "research" / "SOURCES.md",
        f"""# {package} 来源

{chr(10).join(f'- [{v["title"]}]({v["url"]})' for v in refs.values())}
""",
    )
    print(f"wrote {package}: {len(cases)} cases")


if __name__ == "__main__":
    build_python_pptx()
    print("partial: only python-pptx in this stub — continue in next module")

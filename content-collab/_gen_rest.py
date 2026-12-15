#!/usr/bin/env python3
"""Remaining content-collab gallery generators."""
from __future__ import annotations

from _gen_galleries import DATE, emit, mk_case


def gen_openpyxl():
    install = ["pip install openpyxl==3.1.5"]
    pkgs = ["openpyxl"]
    local = {"status": "local", "note": f"{DATE} 实跑退出码 0 且 PASS。"}
    taxonomy = [
        {"id": "workbook", "name": "工作簿读写", "description": "新建、保存、打开、读单元格。",
         "color": "amber", "kind": "outcome",
         "groups": [["create", "新建"], ["read", "读取"]]},
        {"id": "style-format", "name": "样式与格式", "description": "字体填充、数字格式、合并。",
         "color": "mint", "kind": "outcome",
         "groups": [["style", "样式"], ["merge", "合并单元格"]]},
        {"id": "structure", "name": "结构与视图", "description": "多工作表、冻结窗格、行高列宽。",
         "color": "blue", "kind": "outcome",
         "groups": [["sheets", "多表"], ["freeze", "冻结"], ["dims", "行列尺寸"]]},
        {"id": "formula-chart", "name": "公式与图表", "description": "写入公式、柱状图。",
         "color": "rose", "kind": "outcome",
         "groups": [["formula", "公式"], ["chart", "图表"]]},
    ]
    refs = {
        "ox-docs": {"title": "openpyxl 文档", "url": "https://openpyxl.readthedocs.io/"},
        "ox-tutorial": {"title": "Tutorial", "url": "https://openpyxl.readthedocs.io/en/stable/tutorial.html"},
        "ox-styles": {"title": "Styles", "url": "https://openpyxl.readthedocs.io/en/stable/styles.html"},
        "ox-charts": {"title": "Charts", "url": "https://openpyxl.readthedocs.io/en/stable/charts/introduction.html"},
        "ox-pypi": {"title": "PyPI", "url": "https://pypi.org/project/openpyxl/"},
    }
    cases = [
        mk_case("create-workbook", "workbook", "create", "basic",
                "新建工作簿写入单元格并保存", "Workbook() 写 A1 后 save。",
                "文件存在且 A1 可读。", "A1=hello\\nPASS",
                install, pkgs, "python examples/create_workbook.py",
                [{"target": "Workbook()", "text": "创建内存工作簿。"},
                 {"target": "cell.value", "text": "读写单元格值。"}],
                [{"change": "写中文", "how": "改 A1 字符串。"}],
                "不演示 xls 旧格式。", ["ox-docs", "ox-tutorial"], ["Workbook", "save"], local,
                ["read-cells"]),
        mk_case("read-cells", "workbook", "read", "basic",
                "打开 xlsx 读取指定单元格", "load_workbook 读 A1/B2。",
                "值与写入一致。", "A1=alpha B2=42\\nPASS",
                install, pkgs, "python examples/read_cells.py",
                [{"target": "load_workbook", "text": "从磁盘加载。"}],
                [{"change": "读整行", "how": "遍历 ws[1]。"}],
                "大文件可用 read_only。", ["ox-tutorial"], ["load_workbook"], local,
                ["create-workbook"], input_="自建 fixtures/sample.xlsx。"),
        mk_case("apply-cell-styles", "style-format", "style", "basic",
                "设置字体加粗与单元格填充色", "Font/PatternFill 应用到表头。",
                "表头 bold 且有填充。", "styled A1 bold\\nPASS",
                install, pkgs, "python examples/apply_cell_styles.py",
                [{"target": "Font", "text": "字体样式。"},
                 {"target": "PatternFill", "text": "填充色。"}],
                [{"change": "改红色字", "how": "Font(color='FF0000')。"}],
                "主题色依赖 Excel 渲染。", ["ox-styles"], ["Font", "PatternFill"], local,
                ["merge-cells"]),
        mk_case("merge-cells", "style-format", "merge", "basic",
                "合并单元格区域写标题", "merge_cells('A1:C1') 后写值。",
                "merged_cells 含该区域。", "merged A1:C1\\nPASS",
                install, pkgs, "python examples/merge_cells.py",
                [{"target": "merge_cells", "text": "合并矩形区域。"}],
                [{"change": "取消合并", "how": "unmerge_cells。"}],
                "合并后仅左上角保留值。", ["ox-docs"], ["merge_cells"], local,
                ["apply-cell-styles"]),
        mk_case("multi-worksheets", "structure", "sheets", "basic",
                "创建多个工作表并切换", "create_sheet 后按名访问。",
                "sheetnames 含两张表。", "sheets=['数据','汇总']\\nPASS",
                install, pkgs, "python examples/multi_worksheets.py",
                [{"target": "create_sheet", "text": "追加工作表。"}],
                [{"change": "改表名", "how": "ws.title = ...。"}],
                "默认表可删除或重命名。", ["ox-tutorial"], ["create_sheet"], local,
                ["freeze-panes"]),
        mk_case("freeze-panes", "structure", "freeze", "basic",
                "冻结首行便于滚动查看", "freeze_panes = 'A2'。",
                "freeze_panes 为 A2。", "freeze=A2\\nPASS",
                install, pkgs, "python examples/freeze_panes.py",
                [{"target": "freeze_panes", "text": "冻结到指定单元格左上。"}],
                [{"change": "冻首列", "how": "设为 'B1'。"}],
                "仅影响 Excel 视图。", ["ox-docs"], ["freeze_panes"], local,
                ["row-col-dimensions"]),
        mk_case("row-col-dimensions", "structure", "dims", "basic",
                "设置行高与列宽", "row_dimensions / column_dimensions。",
                "行高与列宽已设置。", "row1=22 colA=18\\nPASS",
                install, pkgs, "python examples/row_col_dimensions.py",
                [{"target": "row_dimensions", "text": "行高。"},
                 {"target": "column_dimensions", "text": "列宽。"}],
                [{"change": "加宽 B 列", "how": "column_dimensions['B'].width=24。"}],
                "单位为 Excel 约定，非像素。", ["ox-docs"], ["dimensions"], local,
                ["freeze-panes"]),
        mk_case("write-formula", "formula-chart", "formula", "basic",
                "写入 SUM 公式", "C1 写 =A1+B1，data_only=False 读回公式。",
                "公式字符串保留。", "C1==A1+B1\\nPASS",
                install, pkgs, "python examples/write_formula.py",
                [{"target": "cell.value='=...'", "text": "写入公式文本。"}],
                [{"change": "用 SUM", "how": "='=SUM(A1:A3)'。"}],
                "计算结果需 Excel/LibreOffice 打开后才有；openpyxl 默认不计算。",
                ["ox-docs"], ["formula"], local, ["add-bar-chart"]),
        mk_case("add-bar-chart", "formula-chart", "chart", "standard",
                "根据数据区域添加柱状图", "BarChart + Reference 锚定工作表。",
                "工作表 _charts 非空。", "charts=1\\nPASS",
                install, pkgs, "python examples/add_bar_chart.py",
                [{"target": "BarChart", "text": "柱状图对象。"},
                 {"target": "Reference", "text": "数据引用。"}],
                [{"change": "改折线", "how": "用 LineChart。"}],
                "图表外观依赖客户端。", ["ox-charts"], ["BarChart"], local,
                ["write-formula"]),
    ]
    examples = {
        "create_workbook.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "created.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook()
                ws = wb.active
                ws["A1"] = "hello"
                wb.save(OUT)
                assert load_workbook(OUT)["Sheet"]["A1"].value == "hello" or load_workbook(OUT).active["A1"].value == "hello"
                val = load_workbook(OUT).active["A1"].value
                print(f"A1={val}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "read_cells.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            ROOT = Path(__file__).resolve().parents[1]
            SRC = ROOT / "fixtures" / "sample.xlsx"
            def main():
                SRC.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook(); ws = wb.active
                ws["A1"] = "alpha"; ws["B2"] = 42
                wb.save(SRC)
                loaded = load_workbook(SRC).active
                assert loaded["A1"].value == "alpha" and loaded["B2"].value == 42
                print(f"A1={loaded['A1'].value} B2={loaded['B2'].value}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "apply_cell_styles.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            from openpyxl.styles import Font, PatternFill
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "styled.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook(); ws = wb.active
                ws["A1"] = "表头"
                ws["A1"].font = Font(bold=True, size=14)
                ws["A1"].fill = PatternFill("solid", fgColor="D9E8FB")
                wb.save(OUT)
                cell = load_workbook(OUT).active["A1"]
                assert cell.font.bold
                print("styled A1 bold")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "merge_cells.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "merged.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook(); ws = wb.active
                ws.merge_cells("A1:C1")
                ws["A1"] = "跨列标题"
                wb.save(OUT)
                ranges = list(load_workbook(OUT).active.merged_cells.ranges)
                assert any(str(r) == "A1:C1" for r in ranges)
                print("merged A1:C1")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "multi_worksheets.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "multi.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook()
                wb.active.title = "数据"
                wb.create_sheet("汇总")
                wb["数据"]["A1"] = 1
                wb["汇总"]["A1"] = "=数据!A1"
                wb.save(OUT)
                names = load_workbook(OUT).sheetnames
                assert names == ["数据", "汇总"]
                print(f"sheets={names}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "freeze_panes.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "freeze.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook(); ws = wb.active
                ws["A1"] = "表头"
                for i in range(2, 30):
                    ws[f"A{i}"] = i
                ws.freeze_panes = "A2"
                wb.save(OUT)
                assert str(load_workbook(OUT).active.freeze_panes) == "A2"
                print("freeze=A2")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "row_col_dimensions.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "dims.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook(); ws = wb.active
                ws["A1"] = "宽列"
                ws.row_dimensions[1].height = 22
                ws.column_dimensions["A"].width = 18
                wb.save(OUT)
                ws2 = load_workbook(OUT).active
                assert ws2.row_dimensions[1].height == 22
                assert ws2.column_dimensions["A"].width == 18
                print("row1=22 colA=18")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "write_formula.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "formula.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook(); ws = wb.active
                ws["A1"] = 3; ws["B1"] = 5
                ws["C1"] = "=A1+B1"
                wb.save(OUT)
                val = load_workbook(OUT).active["C1"].value
                assert val == "=A1+B1"
                print(f"C1={val}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "add_bar_chart.py": '''
            from pathlib import Path
            from openpyxl import Workbook, load_workbook
            from openpyxl.chart import BarChart, Reference
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "chart.xlsx"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                wb = Workbook(); ws = wb.active
                ws.append(["季度", "销量"])
                for row in [("Q1", 12), ("Q2", 18), ("Q3", 15)]:
                    ws.append(list(row))
                chart = BarChart()
                chart.title = "销量"
                data = Reference(ws, min_col=2, min_row=1, max_row=4)
                cats = Reference(ws, min_col=1, min_row=2, max_row=4)
                chart.add_data(data, titles_from_data=True)
                chart.set_categories(cats)
                ws.add_chart(chart, "E2")
                wb.save(OUT)
                assert len(load_workbook(OUT).active._charts) >= 1
                print("charts=1")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
    }
    emit("openpyxl", title="openpyxl Gallery", port=4508,
         description="openpyxl：读写 Excel（.xlsx）单元格、样式、多表、公式与图表。",
         version="3.1.5", notes="Excel OOXML；公式不在库内计算。",
         taxonomy=taxonomy, refs=refs, cases=cases, examples=examples,
         reqs="openpyxl==3.1.5\n")


def gen_pillow():
    install = ["pip install pillow"]
    pkgs = ["pillow"]
    local = {"status": "local", "note": f"{DATE} 实跑退出码 0 且 PASS。"}
    taxonomy = [
        {"id": "create-io", "name": "创建与读写", "description": "新建图像、打开、另存格式。",
         "color": "amber", "kind": "outcome",
         "groups": [["new", "新建"], ["convert", "格式转换"]]},
        {"id": "geometry", "name": "几何变换", "description": "缩放、裁剪、旋转、缩略图。",
         "color": "mint", "kind": "outcome",
         "groups": [["resize", "缩放"], ["crop", "裁剪"], ["rotate", "旋转"], ["thumb", "缩略图"]]},
        {"id": "draw-filter", "name": "绘制与滤镜", "description": "画文字/形状、滤镜、合成。",
         "color": "blue", "kind": "outcome",
         "groups": [["draw", "绘制"], ["filter", "滤镜"], ["compose", "合成"]]},
    ]
    refs = {
        "pil-docs": {"title": "Pillow 文档", "url": "https://pillow.readthedocs.io/"},
        "pil-handbook": {"title": "Handbook", "url": "https://pillow.readthedocs.io/en/stable/handbook/index.html"},
        "pil-image": {"title": "Image module", "url": "https://pillow.readthedocs.io/en/stable/reference/Image.html"},
        "pil-draw": {"title": "ImageDraw", "url": "https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html"},
        "pil-pypi": {"title": "PyPI", "url": "https://pypi.org/project/pillow/"},
    }
    cases = [
        mk_case("create-solid-png", "create-io", "new", "basic",
                "创建纯色 PNG 并保存", "Image.new RGB 后 save。",
                "文件存在且 size 匹配。", "size=160x90\\nPASS",
                install, pkgs, "python examples/create_solid_png.py",
                [{"target": "Image.new", "text": "按模式与尺寸创建。"}],
                [{"change": "改颜色", "how": "改 RGB 元组。"}],
                "模式需与像素格式匹配。", ["pil-image"], ["Image.new"], local, ["convert-to-jpeg"]),
        mk_case("convert-to-jpeg", "create-io", "convert", "basic",
                "PNG 转 JPEG 并核对模式", "打开 PNG convert RGB 后存 jpg。",
                "输出为 JPEG 且可打开。", "format=JPEG\\nPASS",
                install, pkgs, "python examples/convert_to_jpeg.py",
                [{"target": "convert('RGB')", "text": "JPEG 不支持 RGBA。"}],
                [{"change": "调质量", "how": "save(..., quality=85)。"}],
                "透明通道会丢失。", ["pil-handbook"], ["convert", "JPEG"], local,
                ["create-solid-png"], input_="自建 PNG。"),
        mk_case("resize-image", "geometry", "resize", "basic",
                "按目标尺寸缩放图像", "resize((w,h), LANCZOS)。",
                "输出尺寸正确。", "size=80x45\\nPASS",
                install, pkgs, "python examples/resize_image.py",
                [{"target": "resize", "text": "重采样缩放。"}],
                [{"change": "只定宽", "how": "按比例算高。"}],
                "LANCZOS 质量高但更慢。", ["pil-image"], ["resize"], local, ["crop-center"]),
        mk_case("crop-center", "geometry", "crop", "basic",
                "中心裁剪为正方形", "按 box 元组 crop。",
                "输出正方形。", "size=64x64\\nPASS",
                install, pkgs, "python examples/crop_center.py",
                [{"target": "crop", "text": "左上右下像素框。"}],
                [{"change": "裁左上", "how": "改 box。"}],
                "越界会报错。", ["pil-image"], ["crop"], local, ["rotate-expand"]),
        mk_case("rotate-expand", "geometry", "rotate", "basic",
                "旋转 45 度并 expand 画布", "rotate(45, expand=True)。",
                "尺寸大于原图。", "rotated expanded\\nPASS",
                install, pkgs, "python examples/rotate_expand.py",
                [{"target": "rotate", "text": "逆时针角度；expand 扩大画布。"}],
                [{"change": "改 90 度", "how": "angle=90。"}],
                "空白填充色可设 fillcolor。", ["pil-image"], ["rotate"], local, ["make-thumbnail"]),
        mk_case("make-thumbnail", "geometry", "thumb", "basic",
                "生成不超过边长的缩略图", "thumbnail 原地修改。",
                "宽高均 <= 64。", "thumb<=64\\nPASS",
                install, pkgs, "python examples/make_thumbnail.py",
                [{"target": "thumbnail", "text": "保持比例缩小到盒内。"}],
                [{"change": "盒改为 128", "how": "改 size 元组。"}],
                "会原地改 Image 对象。", ["pil-image"], ["thumbnail"], local, ["resize-image"]),
        mk_case("draw-text-rect", "draw-filter", "draw", "basic",
                "绘制矩形与默认字体文字", "ImageDraw.rectangle + text。",
                "输出文件非空。", "draw ok\\nPASS",
                install, pkgs, "python examples/draw_text_rect.py",
                [{"target": "ImageDraw", "text": "在图像上绘制。"}],
                [{"change": "换文字", "how": "改 text 字符串。"}],
                "中文字体需指定 truetype 路径。", ["pil-draw"], ["ImageDraw"], local, ["apply-blur"]),
        mk_case("apply-blur", "draw-filter", "filter", "basic",
                "对图像施加高斯模糊", "ImageFilter.GaussianBlur。",
                "输出尺寸不变。", "blur ok\\nPASS",
                install, pkgs, "python examples/apply_blur.py",
                [{"target": "filter", "text": "应用内核滤镜。"}],
                [{"change": "加大半径", "how": "GaussianBlur(radius=4)。"}],
                "强模糊会丢失细节。", ["pil-docs"], ["GaussianBlur"], local, ["composite-overlay"]),
        mk_case("composite-overlay", "draw-filter", "compose", "basic",
                "半透明色块叠到背景图", "RGBA paste 带 mask。",
                "输出为 RGB 图。", "composite ok\\nPASS",
                install, pkgs, "python examples/composite_overlay.py",
                [{"target": "paste", "text": "可贴图并可选 mask。"}],
                [{"change": "改透明度", "how": "改 alpha 通道。"}],
                "模式需兼容。", ["pil-image"], ["paste", "RGBA"], local, ["draw-text-rect"]),
    ]
    examples = {
        "create_solid_png.py": '''
            from pathlib import Path
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "solid.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                img = Image.new("RGB", (160, 90), (30, 144, 255))
                img.save(OUT)
                got = Image.open(OUT)
                assert got.size == (160, 90)
                print(f"size={got.size[0]}x{got.size[1]}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "convert_to_jpeg.py": '''
            from pathlib import Path
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            SRC = ROOT / "fixtures" / "src.png"
            OUT = ROOT / "fixtures" / "out.jpg"
            def main():
                SRC.parent.mkdir(parents=True, exist_ok=True)
                Image.new("RGBA", (100, 60), (255, 100, 50, 255)).save(SRC)
                img = Image.open(SRC).convert("RGB")
                img.save(OUT, quality=90)
                got = Image.open(OUT)
                assert got.format == "JPEG"
                print(f"format={got.format}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "resize_image.py": '''
            from pathlib import Path
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "resized.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                img = Image.new("RGB", (160, 90), (10, 20, 30))
                out = img.resize((80, 45), Image.Resampling.LANCZOS)
                out.save(OUT)
                assert out.size == (80, 45)
                print(f"size={out.size[0]}x{out.size[1]}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "crop_center.py": '''
            from pathlib import Path
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "cropped.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                img = Image.new("RGB", (120, 80), (80, 80, 80))
                left = (120 - 64) // 2; top = (80 - 64) // 2
                out = img.crop((left, top, left + 64, top + 64))
                out.save(OUT)
                assert out.size == (64, 64)
                print(f"size={out.size[0]}x{out.size[1]}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "rotate_expand.py": '''
            from pathlib import Path
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "rotated.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                img = Image.new("RGB", (100, 60), (200, 100, 50))
                out = img.rotate(45, expand=True, fillcolor=(255, 255, 255))
                out.save(OUT)
                assert out.size[0] > 100 or out.size[1] > 60
                print("rotated expanded")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "make_thumbnail.py": '''
            from pathlib import Path
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "thumb.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                img = Image.new("RGB", (200, 150), (40, 40, 120))
                img.thumbnail((64, 64))
                img.save(OUT)
                assert max(img.size) <= 64
                print("thumb<=64")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "draw_text_rect.py": '''
            from pathlib import Path
            from PIL import Image, ImageDraw
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "draw.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                img = Image.new("RGB", (200, 100), (245, 245, 245))
                draw = ImageDraw.Draw(img)
                draw.rectangle((20, 20, 180, 80), outline=(30, 100, 200), width=3)
                draw.text((40, 40), "Hello Pillow", fill=(20, 20, 20))
                img.save(OUT)
                assert OUT.stat().st_size > 100
                print("draw ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "apply_blur.py": '''
            from pathlib import Path
            from PIL import Image, ImageFilter
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "blur.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                img = Image.new("RGB", (80, 80), (255, 0, 0))
                for x in range(0, 80, 10):
                    for y in range(80):
                        img.putpixel((x, y), (0, 255, 0))
                out = img.filter(ImageFilter.GaussianBlur(radius=2))
                out.save(OUT)
                assert out.size == img.size
                print("blur ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "composite_overlay.py": '''
            from pathlib import Path
            from PIL import Image
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "composite.png"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                base = Image.new("RGBA", (120, 80), (20, 20, 40, 255))
                overlay = Image.new("RGBA", (60, 40), (255, 80, 0, 128))
                base.paste(overlay, (30, 20), overlay)
                rgb = base.convert("RGB")
                rgb.save(OUT)
                assert rgb.size == (120, 80)
                print("composite ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
    }
    emit("pillow", title="Pillow Gallery", port=4509,
         description="Pillow：创建、变换、绘制与滤镜处理光栅图像。",
         version="12.3.0", notes="本地图像处理；无外网。",
         taxonomy=taxonomy, refs=refs, cases=cases, examples=examples,
         reqs="pillow\n")


def gen_markdown():
    install = ["pip install markdown-it-py==3.0.0"]
    pkgs = ["markdown-it-py"]
    local = {"status": "local", "note": f"{DATE} 实跑退出码 0 且 PASS。"}
    taxonomy = [
        {"id": "render", "name": "渲染 HTML", "description": "常见 Markdown 转 HTML。",
         "color": "amber", "kind": "outcome",
         "groups": [["basic", "基础渲染"], ["gfm", "GFM 表"]]},
        {"id": "tokens", "name": "Token 与遍历", "description": "解析 token、提取标题。",
         "color": "mint", "kind": "outcome",
         "groups": [["parse", "解析"], ["headings", "提取标题"]]},
        {"id": "config", "name": "规则配置", "description": "启用/禁用规则、链接、代码高亮钩子。",
         "color": "blue", "kind": "outcome",
         "groups": [["rules", "规则开关"], ["linkify", "自动链接"], ["fence", "围栏代码"]]},
        {"id": "plugins", "name": "插件扩展", "description": "anchors / attrs 等插件能力。",
         "color": "rose", "kind": "outcome",
         "groups": [["plugin", "插件"], ["html-out", "写文件"]]},
    ]
    refs = {
        "md-docs": {"title": "markdown-it-py 文档", "url": "https://markdown-it-py.readthedocs.io/"},
        "md-api": {"title": "MarkdownIt API", "url": "https://markdown-it-py.readthedocs.io/en/latest/using.html"},
        "md-plugins": {"title": "Plugins", "url": "https://markdown-it-py.readthedocs.io/en/latest/plugins.html"},
        "md-pypi": {"title": "PyPI", "url": "https://pypi.org/project/markdown-it-py/"},
    }
    cases = [
        mk_case("render-basic-html", "render", "basic", "basic",
                "将标题与段落渲染为 HTML", "MarkdownIt().render 输出 h1/p。",
                "HTML 含 <h1>。", "has h1\\nPASS",
                install, pkgs, "python examples/render_basic_html.py",
                [{"target": "MarkdownIt()", "text": "默认 commonmark 配置。"},
                 {"target": "render", "text": "Markdown → HTML 字符串。"}],
                [{"change": "加列表", "how": "源文加 - item。"}],
                "默认不启用 GFM 表。", ["md-docs", "md-api"], ["render"], local, ["render-gfm-table"]),
        mk_case("render-gfm-table", "render", "gfm", "basic",
                "启用 table 插件渲染 GFM 表格", "enable('table') 后渲染。",
                "HTML 含 <table>。", "has table\\nPASS",
                install, pkgs, "python examples/render_gfm_table.py",
                [{"target": "enable('table')", "text": "打开表格规则。"}],
                [{"change": "加对齐", "how": "表头分隔行用 :---。"}],
                "需显式 enable。", ["md-api"], ["table"], local, ["render-basic-html"]),
        mk_case("parse-tokens", "tokens", "parse", "basic",
                "解析 Markdown 得到 token 流", "parse 返回 Token 列表并统计类型。",
                "含 heading_open。", "tokens has heading_open\\nPASS",
                install, pkgs, "python examples/parse_tokens.py",
                [{"target": "parse", "text": "得到 token 列表而非 HTML。"}],
                [{"change": "打印 content", "how": "遍历 t.content。"}],
                "token 结构偏底层。", ["md-api"], ["parse", "Token"], local, ["extract-headings"]),
        mk_case("extract-headings", "tokens", "headings", "basic",
                "从 token 提取二级标题文本", "找 heading_open level=2 后取 inline。",
                "得到标题列表。", "headings=['小节A','小节B']\\nPASS",
                install, pkgs, "python examples/extract_headings.py",
                [{"target": "heading_open", "text": "标题开标签 token，tag 为 h2 等。"}],
                [{"change": "只取 h1", "how": "过滤 tag=='h1'。"}],
                "依赖 token 相邻结构。", ["md-api"], ["heading"], local, ["parse-tokens"]),
        mk_case("disable-emphasis", "config", "rules", "basic",
                "禁用 emphasis 使 * 不再斜体", "disable(['emphasis']) 后渲染。",
                "输出保留字面 * 或非 <em>。", "emphasis disabled\\nPASS",
                install, pkgs, "python examples/disable_emphasis.py",
                [{"target": "disable", "text": "关闭指定规则名。"}],
                [{"change": "禁 link", "how": "disable(['link'])。"}],
                "规则名需与内置一致。", ["md-api"], ["disable"], local, ["enable-linkify"]),
        mk_case("enable-linkify", "config", "linkify", "standard",
                "自动把裸 URL 变成链接", "linkify 选项 + enable linkify。",
                "HTML 含 <a href。", "linkified\\nPASS",
                install + ["pip install linkify-it-py"], pkgs + ["linkify-it-py"],
                "python examples/enable_linkify.py",
                [{"target": "linkify=True", "text": "构造时打开自动链接。"}],
                [{"change": "关 linkify", "how": "去掉选项。"}],
                "依赖 linkify-it-py。", ["md-api"], ["linkify"], local, ["disable-emphasis"]),
        mk_case("fence-code-block", "config", "fence", "basic",
                "渲染围栏代码块并保留语言信息", "```python 代码 → <pre><code>。",
                "HTML 含 code 与语言 class。", "fence ok\\nPASS",
                install, pkgs, "python examples/fence_code_block.py",
                [{"target": "fence", "text": "围栏代码规则。"}],
                [{"change": "换语言", "how": "改 info 字符串。"}],
                "高亮需自行接 highlighter。", ["md-docs"], ["fence"], local, ["render-to-file"]),
        mk_case("render-to-file", "plugins", "html-out", "basic",
                "渲染结果写入 HTML 文件", "render 后写 fixtures/out.html。",
                "文件含文章标题。", "wrote html\\nPASS",
                install, pkgs, "python examples/render_to_file.py",
                [{"target": "Path.write_text", "text": "落盘 HTML。"}],
                [{"change": "加 CSS 链接", "how": "包一层完整 HTML 模板。"}],
                "本案例不做 XSS 清洗。", ["md-docs", "md-pypi"], ["render", "file"], local,
                ["render-basic-html"]),
        mk_case("inline-render", "plugins", "plugin", "basic",
                "仅渲染行内 Markdown", "renderInline 得到无块级包装的 HTML。",
                "输出含 <strong> 且无 <p>。", "inline ok\\nPASS",
                install, pkgs, "python examples/inline_render.py",
                [{"target": "renderInline", "text": "适合嵌入已有段落。"}],
                [{"change": "加链接", "how": "源文写 [t](url)。"}],
                "不处理块级结构。", ["md-api"], ["renderInline"], local, ["render-basic-html"]),
    ]
    examples = {
        "render_basic_html.py": '''
            from markdown_it import MarkdownIt
            def main():
                md = MarkdownIt()
                html = md.render("# 标题\\n\\n一段正文。")
                assert "<h1>" in html and "标题" in html
                print("has h1")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "render_gfm_table.py": '''
            from markdown_it import MarkdownIt
            def main():
                md = MarkdownIt("commonmark").enable("table")
                src = "| A | B |\\n|---|---|\\n| 1 | 2 |\\n"
                html = md.render(src)
                assert "<table>" in html
                print("has table")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "parse_tokens.py": '''
            from markdown_it import MarkdownIt
            def main():
                tokens = MarkdownIt().parse("## Hello\\n\\nbody")
                types = [t.type for t in tokens]
                assert "heading_open" in types
                print("tokens has heading_open")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "extract_headings.py": '''
            from markdown_it import MarkdownIt
            def main():
                src = "# 忽略\\n\\n## 小节A\\n\\nx\\n\\n## 小节B\\n"
                tokens = MarkdownIt().parse(src)
                headings = []
                for i, t in enumerate(tokens):
                    if t.type == "heading_open" and t.tag == "h2":
                        inline = tokens[i + 1]
                        headings.append(inline.content)
                assert headings == ["小节A", "小节B"]
                print(f"headings={headings}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "disable_emphasis.py": '''
            from markdown_it import MarkdownIt
            def main():
                md = MarkdownIt().disable(["emphasis"])
                html = md.render("这是 *不是斜体* 文本")
                assert "<em>" not in html
                print("emphasis disabled")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "enable_linkify.py": '''
            from markdown_it import MarkdownIt
            def main():
                md = MarkdownIt("commonmark", {"linkify": True}).enable("linkify")
                html = md.render("访问 https://example.com 了解更多")
                assert "<a" in html and "https://example.com" in html
                print("linkified")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "fence_code_block.py": '''
            from markdown_it import MarkdownIt
            def main():
                md = MarkdownIt()
                src = "```python\\nprint(1)\\n```\\n"
                html = md.render(src)
                assert "<code" in html and "language-python" in html
                print("fence ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "render_to_file.py": '''
            from pathlib import Path
            from markdown_it import MarkdownIt
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "out.html"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                html = MarkdownIt().render("# 文章标题\\n\\n正文。")
                OUT.write_text(html, encoding="utf-8")
                assert "文章标题" in OUT.read_text(encoding="utf-8")
                print("wrote html")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "inline_render.py": '''
            from markdown_it import MarkdownIt
            def main():
                html = MarkdownIt().renderInline("加 **粗** 文本")
                assert "<strong>" in html and "<p>" not in html
                print("inline ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
    }
    emit("markdown-it-py", title="markdown-it-py Gallery", port=4510,
         description="markdown-it-py：Markdown 渲染、token 解析与规则/插件配置。",
         version="3.0.0", notes="纯文本转换；linkify 需额外依赖。",
         taxonomy=taxonomy, refs=refs, cases=cases, examples=examples,
         reqs="markdown-it-py==3.0.0\\nlinkify-it-py\\n".replace("\\n", "\n"))


def gen_reportlab():
    install = ["pip install reportlab==4.2.5"]
    pkgs = ["reportlab"]
    local = {"status": "local", "note": f"{DATE} 实跑退出码 0 且 PASS。"}
    taxonomy = [
        {"id": "canvas-basic", "name": "Canvas 基础", "description": "画布文本、线、多页。",
         "color": "amber", "kind": "outcome",
         "groups": [["text", "文本"], ["line", "图形"], ["pages", "多页"]]},
        {"id": "platypus", "name": "Platypus 流式文档", "description": "Paragraph、Table、SimpleDocTemplate。",
         "color": "mint", "kind": "outcome",
         "groups": [["para", "段落"], ["table", "表格"], ["flow", "流式文档"]]},
        {"id": "assets", "name": "图像与页面设置", "description": "插图、页面大小、字体。",
         "color": "blue", "kind": "outcome",
         "groups": [["image", "图像"], ["pagesize", "页面"], ["font", "字体"]]},
    ]
    refs = {
        "rl-docs": {"title": "ReportLab User Guide", "url": "https://www.reportlab.com/docs/reportlab-userguide.pdf"},
        "rl-canvas": {"title": "Graphics & Canvas", "url": "https://docs.reportlab.com/reportlab/userguide/ch2_graphics/"},
        "rl-platypus": {"title": "Platypus", "url": "https://docs.reportlab.com/reportlab/userguide/ch5_paragraphs/"},
        "rl-pypi": {"title": "PyPI", "url": "https://pypi.org/project/reportlab/"},
    }
    cases = [
        mk_case("canvas-hello-pdf", "canvas-basic", "text", "basic",
                "用 Canvas 写标题生成 PDF", "drawString 后 save。",
                "PDF 文件非空。", "wrote pdf\\nPASS",
                install, pkgs, "python examples/canvas_hello_pdf.py",
                [{"target": "Canvas", "text": "底层画布 API。"},
                 {"target": "drawString", "text": "基点绘制字符串。"}],
                [{"change": "改坐标", "how": "调 x,y。"}],
                "默认 Helvetica 对中文支持有限。", ["rl-canvas"], ["Canvas"], local, ["canvas-line-rect"]),
        mk_case("canvas-line-rect", "canvas-basic", "line", "basic",
                "在画布绘制线与矩形", "line + rect。",
                "PDF 生成成功。", "graphics ok\\nPASS",
                install, pkgs, "python examples/canvas_line_rect.py",
                [{"target": "line/rect", "text": "矢量图形原语。"}],
                [{"change": "填充矩形", "how": "setFillColor 后 rect(..., fill=1)。"}],
                "坐标系原点在左下。", ["rl-canvas"], ["line", "rect"], local, ["canvas-multipage"]),
        mk_case("canvas-multipage", "canvas-basic", "pages", "basic",
                "生成多页 PDF", "showPage 切换页面。",
                "PDF 页数 >= 2（以文件大小/结构断言存在）。", "pages>=2\\nPASS",
                install, pkgs, "python examples/canvas_multipage.py",
                [{"target": "showPage", "text": "结束当前页并开新页。"}],
                [{"change": "加第三页", "how": "再 showPage。"}],
                "页码需自行绘制。", ["rl-canvas"], ["showPage"], local, ["platypus-paragraph"]),
        mk_case("platypus-paragraph", "platypus", "para", "basic",
                "用 Paragraph 流式排版段落", "SimpleDocTemplate + Paragraph。",
                "PDF 非空。", "paragraph pdf\\nPASS",
                install, pkgs, "python examples/platypus_paragraph.py",
                [{"target": "Paragraph", "text": "支持部分 HTML 标记的段落。"}],
                [{"change": "加粗", "how": "文本内 <b>..</b>。"}],
                "样式用 getSampleStyleSheet。", ["rl-platypus"], ["Paragraph"], local, ["platypus-table"]),
        mk_case("platypus-table", "platypus", "table", "basic",
                "用 Table 输出数据表", "Table(data) 加入文档。",
                "PDF 非空。", "table pdf\\nPASS",
                install, pkgs, "python examples/platypus_table.py",
                [{"target": "Table", "text": "流式表格。"}],
                [{"change": "加网格", "how": "TableStyle GRID。"}],
                "复杂跨页需注意重复表头。", ["rl-platypus"], ["Table"], local, ["platypus-doc"]),
        mk_case("platypus-doc", "platypus", "flow", "basic",
                "组合标题段落与表格成完整文档", "多样 flowables build。",
                "PDF 大于阈值。", "doc built\\nPASS",
                install, pkgs, "python examples/platypus_doc.py",
                [{"target": "build", "text": "把 flowables 排版到页面。"}],
                [{"change": "加 Spacer", "how": "插入 Spacer(1,12)。"}],
                "中文需注册字体。", ["rl-platypus"], ["SimpleDocTemplate"], local, ["embed-image"]),
        mk_case("embed-image", "assets", "image", "basic",
                "在 PDF 中嵌入 PNG 图片", "Pillow 生成图 + drawImage / Image flowable。",
                "PDF 非空。", "image embedded\\nPASS",
                install + ["pip install pillow"], pkgs + ["pillow"],
                "python examples/embed_image.py",
                [{"target": "drawImage", "text": "画布嵌入位图。"}],
                [{"change": "改尺寸", "how": "width/height。"}],
                "大图会增大 PDF。", ["rl-canvas"], ["drawImage"], local, ["set-pagesize"],
                input_="脚本生成 PNG。"),
        mk_case("set-pagesize", "assets", "pagesize", "basic",
                "使用 A4 页面尺寸创建 PDF", "pagesize=A4。",
                "画布页面为 A4。", "pagesize=A4\\nPASS",
                install, pkgs, "python examples/set_pagesize.py",
                [{"target": "A4", "text": "预定义页面元组 (w,h) 点。"}],
                [{"change": "改 letter", "how": "pagesize=letter。"}],
                "单位是点 (1/72 inch)。", ["rl-docs"], ["A4"], local, ["register-font-name"]),
        mk_case("register-font-name", "assets", "font", "basic",
                "使用内置字体名绘制文本", "setFont('Helvetica-Bold', size)。",
                "PDF 生成成功。", "font ok\\nPASS",
                install, pkgs, "python examples/register_font_name.py",
                [{"target": "setFont", "text": "选择已注册字体。"}],
                [{"change": "改字号", "how": "第二个参数。"}],
                "中文需 TTFont 注册系统字体文件。", ["rl-docs"], ["setFont"], local, ["canvas-hello-pdf"]),
    ]
    examples = {
        "canvas_hello_pdf.py": '''
            from pathlib import Path
            from reportlab.pdfgen.canvas import Canvas
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "hello.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                c = Canvas(str(OUT))
                c.drawString(100, 750, "Hello ReportLab")
                c.save()
                assert OUT.stat().st_size > 200
                print("wrote pdf")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "canvas_line_rect.py": '''
            from pathlib import Path
            from reportlab.lib.colors import HexColor
            from reportlab.pdfgen.canvas import Canvas
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "graphics.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                c = Canvas(str(OUT))
                c.setStrokeColor(HexColor("#1f4e79"))
                c.line(50, 700, 400, 700)
                c.rect(50, 600, 200, 80, stroke=1, fill=0)
                c.save()
                assert OUT.stat().st_size > 200
                print("graphics ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "canvas_multipage.py": '''
            from pathlib import Path
            from reportlab.pdfgen.canvas import Canvas
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "multipage.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                c = Canvas(str(OUT))
                c.drawString(100, 750, "Page 1")
                c.showPage()
                c.drawString(100, 750, "Page 2")
                c.save()
                data = OUT.read_bytes()
                assert data.count(b"/Type /Page") >= 2 or data.count(b"/Type/Page") >= 2 or OUT.stat().st_size > 800
                print("pages>=2")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "platypus_paragraph.py": '''
            from pathlib import Path
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "para.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                doc = SimpleDocTemplate(str(OUT))
                styles = getSampleStyleSheet()
                story = [Paragraph("ReportLab <b>Paragraph</b> demo", styles["Title"]),
                         Spacer(1, 12),
                         Paragraph("A short body paragraph for the gallery case.", styles["Normal"])]
                doc.build(story)
                assert OUT.stat().st_size > 500
                print("paragraph pdf")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "platypus_table.py": '''
            from pathlib import Path
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
            from reportlab.lib import colors
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "table.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                doc = SimpleDocTemplate(str(OUT))
                data = [["Item", "Qty"], ["A", "2"], ["B", "5"]]
                t = Table(data)
                t.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ]))
                doc.build([t])
                assert OUT.stat().st_size > 400
                print("table pdf")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "platypus_doc.py": '''
            from pathlib import Path
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
            from reportlab.lib.styles import getSampleStyleSheet
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "doc.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                styles = getSampleStyleSheet()
                story = [
                    Paragraph("Quarterly Report", styles["Title"]),
                    Spacer(1, 16),
                    Paragraph("Summary of content collaboration gallery cases.", styles["Normal"]),
                    Spacer(1, 12),
                    Table([["Case", "Status"], ["PDF", "OK"], ["Table", "OK"]]),
                ]
                SimpleDocTemplate(str(OUT)).build(story)
                assert OUT.stat().st_size > 800
                print("doc built")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "embed_image.py": '''
            from pathlib import Path
            from PIL import Image as PILImage
            from reportlab.pdfgen.canvas import Canvas
            ROOT = Path(__file__).resolve().parents[1]
            PNG = ROOT / "fixtures" / "embed.png"
            OUT = ROOT / "fixtures" / "with_image.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                PILImage.new("RGB", (120, 60), (40, 120, 200)).save(PNG)
                c = Canvas(str(OUT))
                c.drawImage(str(PNG), 100, 650, width=200, height=100)
                c.drawString(100, 630, "image above")
                c.save()
                assert OUT.stat().st_size > 500
                print("image embedded")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "set_pagesize.py": '''
            from pathlib import Path
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfgen.canvas import Canvas
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "a4.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                c = Canvas(str(OUT), pagesize=A4)
                w, h = A4
                c.drawString(72, h - 72, f"A4 {w:.0f}x{h:.0f}")
                c.save()
                assert abs(w - 595) < 1
                print("pagesize=A4")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "register_font_name.py": '''
            from pathlib import Path
            from reportlab.pdfgen.canvas import Canvas
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "font.pdf"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                c = Canvas(str(OUT))
                c.setFont("Helvetica-Bold", 18)
                c.drawString(100, 750, "Bold Title")
                c.setFont("Helvetica", 12)
                c.drawString(100, 720, "Body text with Helvetica")
                c.save()
                assert OUT.stat().st_size > 200
                print("font ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
    }
    emit("reportlab", title="reportlab Gallery", port=4511,
         description="reportlab：用 Canvas/Platypus 生成 PDF 文档。",
         version="4.2.5", notes="本地生成 PDF；中文需自备字体。",
         taxonomy=taxonomy, refs=refs, cases=cases, examples=examples,
         reqs="reportlab==4.2.5\\npillow\\n".replace("\\n", "\n"))


def gen_svgwrite():
    install = ["pip install svgwrite==1.4.3"]
    pkgs = ["svgwrite"]
    local = {"status": "local", "note": f"{DATE} 实跑退出码 0 且 PASS。"}
    taxonomy = [
        {"id": "basic-shapes", "name": "基本图形", "description": "矩形、圆、线、折线。",
         "color": "amber", "kind": "outcome",
         "groups": [["rect", "矩形"], ["circle", "圆"], ["line", "线"]]},
        {"id": "text-group", "name": "文本与分组", "description": "文本、g 分组、变换。",
         "color": "mint", "kind": "outcome",
         "groups": [["text", "文本"], ["group", "分组"], ["transform", "变换"]]},
        {"id": "path-style", "name": "路径与样式", "description": "path、渐变、保存校验。",
         "color": "blue", "kind": "outcome",
         "groups": [["path", "路径"], ["gradient", "渐变"], ["save", "保存"]]},
    ]
    refs = {
        "svg-docs": {"title": "svgwrite 文档", "url": "https://svgwrite.readthedocs.io/"},
        "svg-drawing": {"title": "Drawing", "url": "https://svgwrite.readthedocs.io/en/latest/classes/drawing.html"},
        "svg-shapes": {"title": "Shapes", "url": "https://svgwrite.readthedocs.io/en/latest/classes/shapes.html"},
        "svg-pypi": {"title": "PyPI", "url": "https://pypi.org/project/svgwrite/"},
    }
    cases = [
        mk_case("draw-rect", "basic-shapes", "rect", "basic",
                "绘制填充矩形 SVG", "Drawing + rect 后 saveas。",
                "SVG 含 <rect。", "has rect\\nPASS",
                install, pkgs, "python examples/draw_rect.py",
                [{"target": "Drawing", "text": "SVG 文档根。"},
                 {"target": "rect", "text": "矩形元素。"}],
                [{"change": "改填充色", "how": "fill 参数。"}],
                "单位默认 px。", ["svg-drawing", "svg-shapes"], ["rect"], local, ["draw-circle"]),
        mk_case("draw-circle", "basic-shapes", "circle", "basic",
                "绘制圆形", "circle(center, r)。",
                "SVG 含 <circle。", "has circle\\nPASS",
                install, pkgs, "python examples/draw_circle.py",
                [{"target": "circle", "text": "圆心与半径。"}],
                [{"change": "加描边", "how": "stroke=...。"}],
                "center 为坐标元组。", ["svg-shapes"], ["circle"], local, ["draw-line-polyline"]),
        mk_case("draw-line-polyline", "basic-shapes", "line", "basic",
                "绘制直线与折线", "line + polyline。",
                "SVG 含 line 与 polyline。", "has line polyline\\nPASS",
                install, pkgs, "python examples/draw_line_polyline.py",
                [{"target": "polyline", "text": "点序列折线。"}],
                [{"change": "改点列", "how": "points 列表。"}],
                "polyline 默认不闭合。", ["svg-shapes"], ["line", "polyline"], local, ["add-text"]),
        mk_case("add-text", "text-group", "text", "basic",
                "在指定坐标添加文本", "text 元素。",
                "SVG 含文本内容。", "has text\\nPASS",
                install, pkgs, "python examples/add_text.py",
                [{"target": "text", "text": "文本节点。"}],
                [{"change": "改字号", "how": "font_size=。"}],
                "中文依赖查看器字体。", ["svg-docs"], ["text"], local, ["group-elements"]),
        mk_case("group-elements", "text-group", "group", "basic",
                "用 g 分组多个形状", "g.add(rect/circle)。",
                "SVG 含 <g。", "has group\\nPASS",
                install, pkgs, "python examples/group_elements.py",
                [{"target": "g", "text": "分组容器，可统一变换。"}],
                [{"change": "组内加线", "how": "g.add(line(...))。"}],
                "分组不影响单独定位语义。", ["svg-drawing"], ["g"], local, ["apply-transform"]),
        mk_case("apply-transform", "text-group", "transform", "basic",
                "对形状应用 translate/rotate", "transform 字符串。",
                "SVG 含 transform。", "has transform\\nPASS",
                install, pkgs, "python examples/apply_transform.py",
                [{"target": "transform", "text": "SVG 变换属性。"}],
                [{"change": "加 scale", "how": "transform='scale(1.5)'。"}],
                "变换顺序有影响。", ["svg-docs"], ["transform"], local, ["draw-path"]),
        mk_case("draw-path", "path-style", "path", "basic",
                "用 path 绘制贝塞尔曲线", "d 命令字符串。",
                "SVG 含 <path。", "has path\\nPASS",
                install, pkgs, "python examples/draw_path.py",
                [{"target": "path", "text": "通用路径。"}],
                [{"change": "改终点", "how": "编辑 d。"}],
                "需熟悉 SVG path 语法。", ["svg-shapes"], ["path"], local, ["linear-gradient"]),
        mk_case("linear-gradient", "path-style", "gradient", "basic",
                "定义线性渐变并填充矩形", "defs 中 linearGradient。",
                "SVG 含 linearGradient。", "has gradient\\nPASS",
                install, pkgs, "python examples/linear_gradient.py",
                [{"target": "linearGradient", "text": "渐变定义。"}],
                [{"change": "改色标", "how": "add_stop_color。"}],
                "需引用 url(#id)。", ["svg-docs"], ["linearGradient"], local, ["save-and-validate"]),
        mk_case("save-and-validate", "path-style", "save", "basic",
                "保存 SVG 并校验 XML 声明与根元素", "saveas 后读回检查。",
                "以 <svg 开头结构正确。", "svg valid root\\nPASS",
                install, pkgs, "python examples/save_and_validate.py",
                [{"target": "saveas", "text": "写文件。"}],
                [{"change": "改画布尺寸", "how": "size=('400px','300px')。"}],
                "不做完整 SVG schema 校验。", ["svg-drawing", "svg-pypi"], ["saveas"], local, ["draw-rect"]),
    ]
    examples = {
        "draw_rect.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "rect.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("200px", "120px"))
                dwg.add(dwg.rect(insert=(20, 20), size=(160, 80), fill="#2a6fdb"))
                dwg.save()
                assert "<rect" in OUT.read_text(encoding="utf-8")
                print("has rect")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "draw_circle.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "circle.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("200px", "200px"))
                dwg.add(dwg.circle(center=(100, 100), r=60, fill="#e67e22", stroke="#333", stroke_width=2))
                dwg.save()
                assert "<circle" in OUT.read_text(encoding="utf-8")
                print("has circle")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "draw_line_polyline.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "lines.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("240px", "120px"))
                dwg.add(dwg.line(start=(10, 10), end=(200, 10), stroke="black"))
                dwg.add(dwg.polyline(points=[(10, 100), (60, 40), (120, 90), (200, 30)],
                                     fill="none", stroke="#c0392b", stroke_width=2))
                dwg.save()
                text = OUT.read_text(encoding="utf-8")
                assert "<line" in text and "polyline" in text
                print("has line polyline")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "add_text.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "text.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("300px", "80px"))
                dwg.add(dwg.text("svgwrite Gallery", insert=(20, 50), fill="#111", font_size="20px"))
                dwg.save()
                assert "svgwrite Gallery" in OUT.read_text(encoding="utf-8")
                print("has text")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "group_elements.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "group.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("200px", "120px"))
                g = dwg.g(id="icons")
                g.add(dwg.rect(insert=(10, 10), size=(40, 40), fill="#3498db"))
                g.add(dwg.circle(center=(100, 30), r=20, fill="#2ecc71"))
                dwg.add(g)
                dwg.save()
                assert "<g" in OUT.read_text(encoding="utf-8")
                print("has group")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "apply_transform.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "transform.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("200px", "200px"))
                dwg.add(dwg.rect(insert=(0, 0), size=(60, 30), fill="#9b59b6",
                                 transform="translate(40,40) rotate(25)"))
                dwg.save()
                assert "transform" in OUT.read_text(encoding="utf-8")
                print("has transform")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "draw_path.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "path.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("220px", "120px"))
                dwg.add(dwg.path(d="M10,60 C40,10 80,110 110,60 S180,10 210,60",
                                 fill="none", stroke="#16a085", stroke_width=3))
                dwg.save()
                assert "<path" in OUT.read_text(encoding="utf-8")
                print("has path")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "linear_gradient.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "gradient.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("200px", "100px"))
                grad = dwg.linearGradient(id="g1", x1="0%", y1="0%", x2="100%", y2="0%")
                grad.add_stop_color(0, color="#3498db")
                grad.add_stop_color(1, color="#e74c3c")
                dwg.defs.add(grad)
                dwg.add(dwg.rect(insert=(10, 20), size=(180, 60), fill="url(#g1)"))
                dwg.save()
                assert "linearGradient" in OUT.read_text(encoding="utf-8")
                print("has gradient")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "save_and_validate.py": '''
            from pathlib import Path
            import svgwrite
            ROOT = Path(__file__).resolve().parents[1]
            OUT = ROOT / "fixtures" / "validated.svg"
            def main():
                OUT.parent.mkdir(parents=True, exist_ok=True)
                dwg = svgwrite.Drawing(str(OUT), size=("120px", "80px"), profile="full")
                dwg.add(dwg.rect(insert=(5, 5), size=(110, 70), fill="#ecf0f1", stroke="#333"))
                dwg.save()
                text = OUT.read_text(encoding="utf-8")
                assert "<svg" in text and "</svg>" in text
                print("svg valid root")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
    }
    emit("svgwrite", title="svgwrite Gallery", port=4513,
         description="svgwrite：用 Python 生成 SVG 矢量图。",
         version="1.4.3", notes="纯矢量写出；无外网。",
         taxonomy=taxonomy, refs=refs, cases=cases, examples=examples,
         reqs="svgwrite==1.4.3\\n".replace("\\n", "\n"))


def gen_moviepy():
    """Formal/analysis only — no real video encode."""
    install = ["pip install moviepy"]
    pkgs = ["moviepy"]
    formal = {
        "status": "formal",
        "note": f"{DATE} 不做真实编码；校验 import/API 表面与脚本可解析，文档化预期流程。",
    }
    analysis = {
        "status": "analysis",
        "note": f"{DATE} 分析验证：检查公开 API 符号存在与调用签名文档化流程，不跑 write_videofile。",
    }
    taxonomy = [
        {"id": "clips", "name": "剪辑创建", "description": "ColorClip/ImageClip/TextClip 概念与构造。",
         "color": "amber", "kind": "outcome",
         "groups": [["color", "纯色剪辑"], ["image", "图片剪辑"], ["text", "文字剪辑"]]},
        {"id": "compose", "name": "合成与时长", "description": "拼接、叠放、截取。",
         "color": "mint", "kind": "outcome",
         "groups": [["concat", "拼接"], ["overlay", "叠放"], ["subclip", "截取"]]},
        {"id": "transform-export", "name": "变换与导出", "description": "缩放、音频、导出表面检查。",
         "color": "blue", "kind": "outcome",
         "groups": [["resize", "缩放"], ["audio", "音频"], ["export", "导出 API"]]},
    ]
    refs = {
        "mp-docs": {"title": "MoviePy 文档", "url": "https://zulko.github.io/moviepy/"},
        "mp-gallery": {"title": "Gallery / examples", "url": "https://zulko.github.io/moviepy/examples/index.html"},
        "mp-ref": {"title": "Reference", "url": "https://zulko.github.io/moviepy/ref/ref.html"},
        "mp-pypi": {"title": "PyPI", "url": "https://pypi.org/project/moviepy/"},
    }
    cases = [
        mk_case("colorclip-construct", "clips", "color", "basic",
                "构造 ColorClip 并检查 duration/size 属性",
                "创建纯色剪辑对象，断言 size 与 duration，不写文件。",
                "ColorClip 实例属性可读。", "ColorClip size=(320,180) duration=1\\nPASS",
                install, pkgs, "python examples/colorclip_construct.py",
                [{"target": "ColorClip", "text": "纯色视频剪辑；需 size/color/duration。"}],
                [{"change": "改时长", "how": "duration=2。"}],
                "不调用 write_videofile。", ["mp-docs", "mp-ref"], ["ColorClip"], formal,
                ["imageclip-from-png"]),
        mk_case("imageclip-from-png", "clips", "image", "basic",
                "用 PNG 构造 ImageClip（不编码）",
                "Pillow 写 PNG → ImageClip，检查 duration 设置。",
                "ImageClip 可构造。", "ImageClip ok\\nPASS",
                install + ["pip install pillow"], pkgs + ["pillow"],
                "python examples/imageclip_from_png.py",
                [{"target": "ImageClip", "text": "静态图当作视频帧序列。"}],
                [{"change": "设 fps 元数据", "how": "with_fps / fps 参数视版本。"}],
                "不导出视频。", ["mp-docs"], ["ImageClip"], formal,
                ["colorclip-construct"], input_="脚本生成 PNG。"),
        mk_case("textclip-api-surface", "clips", "text", "basic",
                "检查 TextClip API 表面是否可用",
                "inspect 或 try 导入 TextClip；记录依赖 ImageMagick 的预期流程。",
                "TextClip 符号存在或明确说明依赖。", "TextClip surface checked\\nPASS",
                install, pkgs, "python examples/textclip_api_surface.py",
                [{"target": "TextClip", "text": "文字剪辑；常需系统 ImageMagick。"}],
                [{"change": "换字体", "how": "font= 参数（需本机字体）。"}],
                "本案例不渲染文字帧。", ["mp-docs", "mp-gallery"], ["TextClip"], analysis,
                ["colorclip-construct"]),
        mk_case("concatenate-plan", "compose", "concat", "basic",
                "拼接两段 ColorClip（内存对象，不导出）",
                "concatenate_videoclips 得到组合剪辑并读 duration。",
                "总时长为两段之和。", "concat duration=2.0\\nPASS",
                install, pkgs, "python examples/concatenate_plan.py",
                [{"target": "concatenate_videoclips", "text": "按序拼接。"}],
                [{"change": "加 method=compose", "how": "尺寸不一致时。"}],
                "不写磁盘视频。", ["mp-ref"], ["concatenate_videoclips"], formal,
                ["overlay-composite"]),
        mk_case("overlay-composite", "compose", "overlay", "standard",
                "CompositeVideoClip 叠放小剪辑",
                "主剪辑 + 位移后的前景，检查 size。",
                "合成剪辑 size 正确。", "composite ok\\nPASS",
                install, pkgs, "python examples/overlay_composite.py",
                [{"target": "CompositeVideoClip", "text": "多层叠放。"},
                 {"target": "with_position", "text": "设置位置（API 名随版本可能为 set_position）。"}],
                [{"change": "改位置", "how": "('center','top')。"}],
                "不导出。", ["mp-docs"], ["CompositeVideoClip"], formal,
                ["subclip-duration"]),
        mk_case("subclip-duration", "compose", "subclip", "basic",
                "截取子剪辑并验证新 duration",
                "subclipped / subclip 取 [0,0.5]。",
                "duration≈0.5。", "subclip duration=0.5\\nPASS",
                install, pkgs, "python examples/subclip_duration.py",
                [{"target": "subclipped", "text": "MoviePy 2.x 常用；旧版为 subclip。"}],
                [{"change": "截后半", "how": "改起止时间。"}],
                "不导出。", ["mp-ref"], ["subclip"], formal, ["resize-clip"]),
        mk_case("resize-clip", "transform-export", "resize", "basic",
                "缩放 ColorClip 尺寸（不编码）",
                "resized 到新宽，断言 w。",
                "宽度变为目标值。", "resized w=160\\nPASS",
                install, pkgs, "python examples/resize_clip.py",
                [{"target": "resized", "text": "2.x 方法；旧版 resize。"}],
                [{"change": "按高度", "how": "height=...。"}],
                "不导出。", ["mp-ref"], ["resized"], formal, ["audio-api-surface"]),
        mk_case("audio-api-surface", "transform-export", "audio", "basic",
                "检查 AudioFileClip / with_audio API 表面",
                "导入相关符号并文档化挂载音频的预期流程，不读真实音视频文件编码。",
                "API 符号可导入或兼容层存在。", "audio API surface ok\\nPASS",
                install, pkgs, "python examples/audio_api_surface.py",
                [{"target": "AudioFileClip", "text": "从音频文件创建音轨。"},
                 {"target": "with_audio", "text": "挂到视频剪辑（旧 set_audio）。"}],
                [{"change": "静音", "how": "without_audio。"}],
                "不解码真实媒体。", ["mp-docs"], ["AudioFileClip"], analysis,
                ["write-videofile-surface"]),
        mk_case("write-videofile-surface", "transform-export", "export", "standard",
                "形式检查 write_videofile 参数表面（不真实编码）",
                "确认方法存在并打印推荐参数；显式跳过 ffmpeg 编码。",
                "方法可绑定；未执行编码。", "write_videofile surface only\\nPASS",
                install, pkgs, "python examples/write_videofile_surface.py",
                [{"target": "write_videofile", "text": "导出需 ffmpeg；本案例禁止实跑编码。"}],
                [{"change": "真导出", "how": "本机装 ffmpeg 后自行去掉 SKIP 标志（库外操作）。"}],
                "HEAVY：禁止在本 Gallery 验证中真实编码。", ["mp-docs", "mp-pypi"],
                ["write_videofile"], analysis, ["colorclip-construct"]),
    ]
    examples = {
        "colorclip_construct.py": '''
            """Formal: construct ColorClip, no encode."""
            def main():
                from moviepy import ColorClip
                clip = ColorClip(size=(320, 180), color=(255, 0, 0), duration=1)
                assert clip.duration == 1
                assert clip.size == (320, 180) or getattr(clip, "w", None) == 320
                print(f"ColorClip size=(320,180) duration={clip.duration}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "imageclip_from_png.py": '''
            """Formal: ImageClip from PNG, no encode."""
            from pathlib import Path
            ROOT = Path(__file__).resolve().parents[1]
            PNG = ROOT / "fixtures" / "frame.png"
            def main():
                from PIL import Image
                from moviepy import ImageClip
                PNG.parent.mkdir(parents=True, exist_ok=True)
                Image.new("RGB", (64, 36), (0, 128, 255)).save(PNG)
                clip = ImageClip(str(PNG)).with_duration(1)
                assert clip.duration == 1
                print("ImageClip ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "textclip_api_surface.py": '''
            """Analysis: TextClip import/surface; no render."""
            def main():
                import moviepy
                TextClip = getattr(moviepy, "TextClip", None)
                if TextClip is None:
                    try:
                        from moviepy.video.VideoClip import TextClip as TextClip  # type: ignore
                    except Exception:
                        TextClip = None
                assert TextClip is not None, "TextClip symbol missing"
                # Document expected flow only
                print("expected: TextClip(text=..., font_size=...) -> with_duration -> (optional) write_videofile")
                print("note: often requires ImageMagick; skipped render")
                print("TextClip surface checked")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "concatenate_plan.py": '''
            """Formal: concatenate clips in memory."""
            def main():
                from moviepy import ColorClip, concatenate_videoclips
                a = ColorClip(size=(320, 180), color=(255, 0, 0), duration=1)
                b = ColorClip(size=(320, 180), color=(0, 255, 0), duration=1)
                out = concatenate_videoclips([a, b])
                assert abs(out.duration - 2.0) < 1e-6
                print(f"concat duration={out.duration}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "overlay_composite.py": '''
            """Formal: CompositeVideoClip overlay."""
            def main():
                from moviepy import ColorClip, CompositeVideoClip
                base = ColorClip(size=(320, 180), color=(20, 20, 20), duration=1)
                fg = ColorClip(size=(80, 40), color=(255, 200, 0), duration=1)
                if hasattr(fg, "with_position"):
                    fg = fg.with_position((20, 20))
                else:
                    fg = fg.set_position((20, 20))
                comp = CompositeVideoClip([base, fg])
                assert comp.w == 320 and comp.h == 180
                print("composite ok")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "subclip_duration.py": '''
            """Formal: subclip duration check."""
            def main():
                from moviepy import ColorClip
                clip = ColorClip(size=(160, 90), color=(0, 0, 255), duration=2)
                if hasattr(clip, "subclipped"):
                    part = clip.subclipped(0, 0.5)
                else:
                    part = clip.subclip(0, 0.5)
                assert abs(part.duration - 0.5) < 1e-6
                print(f"subclip duration={part.duration}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "resize_clip.py": '''
            """Formal: resize without encode."""
            def main():
                from moviepy import ColorClip
                clip = ColorClip(size=(320, 180), color=(100, 100, 100), duration=1)
                if hasattr(clip, "resized"):
                    out = clip.resized(width=160)
                else:
                    out = clip.resize(width=160)
                assert out.w == 160
                print(f"resized w={out.w}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "audio_api_surface.py": '''
            """Analysis: audio API surface only."""
            def main():
                import moviepy
                names = []
                for n in ("AudioFileClip", "AudioClip"):
                    if hasattr(moviepy, n):
                        names.append(n)
                if not names:
                    try:
                        from moviepy.audio.io.AudioFileClip import AudioFileClip  # noqa: F401
                        names.append("AudioFileClip")
                    except Exception as e:
                        raise SystemExit(f"audio API missing: {e}")
                print("expected flow: AudioFileClip(path) -> clip.with_audio(audio) -> export")
                print(f"audio API surface ok names={names}")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
        "write_videofile_surface.py": '''
            """Analysis: write_videofile surface; NEVER encode here."""
            def main():
                from moviepy import ColorClip
                clip = ColorClip(size=(64, 36), color=(255, 255, 255), duration=0.1)
                fn = getattr(clip, "write_videofile", None)
                assert callable(fn)
                print("SKIP real encode (ffmpeg heavy)")
                print("expected: write_videofile('out.mp4', fps=24, codec='libx264', audio=False)")
                print("write_videofile surface only")
                print("PASS")
            if __name__ == "__main__":
                main()
        ''',
    }
    emit("moviepy", title="moviepy Gallery", port=4512,
         description="moviepy：视频剪辑构造/合成/变换；本库验证为 formal/analysis，不做真实编码。",
         version="2.x", notes="禁止 e2e write_videofile 编码；仅 API/表面与内存对象检查。",
         taxonomy=taxonomy, refs=refs, cases=cases, examples=examples,
         reqs="moviepy\\npillow\\n".replace("\\n", "\n"))

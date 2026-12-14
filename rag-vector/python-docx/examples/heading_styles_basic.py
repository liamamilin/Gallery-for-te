"""使用 Heading 1/2/3 样式添加多级标题。"""
from pathlib import Path
from docx import Document
from docx.enum.style import WD_STYLE_TYPE

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "headings.docx"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_heading("一级标题", level=1)
    doc.add_heading("二级标题", level=2)
    doc.add_heading("三级标题", level=3)
    doc.add_paragraph("正文段落，样式为 Normal。")
    doc.save(OUT)
    doc2 = Document(str(OUT))
    styles = [p.style.name for p in doc2.paragraphs if p.text.strip()]
    print("styles:", styles)
    assert "Heading 1" in styles and "Heading 2" in styles and "Heading 3" in styles
    # 确认样式类型存在
    names = {s.name for s in doc2.styles if s.type == WD_STYLE_TYPE.PARAGRAPH}
    assert "Heading 1" in names
    print("PASS")


if __name__ == "__main__":
    main()

"""在两段正文之间插入分页符。"""
import zipfile
from pathlib import Path
from docx import Document
from docx.enum.text import WD_BREAK

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "pagebreak.docx"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_paragraph("第一页内容")
    p = doc.add_paragraph()
    run = p.add_run()
    run.add_break(WD_BREAK.PAGE)
    doc.add_paragraph("第二页内容")
    doc.save(OUT)
    with zipfile.ZipFile(OUT) as zf:
        xml = zf.read("word/document.xml")
    assert b'w:type="page"' in xml
    doc2 = Document(str(OUT))
    texts = [p.text for p in doc2.paragraphs if p.text.strip()]
    assert "第一页内容" in texts and "第二页内容" in texts
    print("paragraphs:", texts)
    print("PASS")


if __name__ == "__main__":
    main()

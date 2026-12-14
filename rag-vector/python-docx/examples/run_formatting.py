"""在同一段落内用多个 Run 设置加粗、斜体与字号。"""
from pathlib import Path
from docx import Document
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "runs.docx"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    p = doc.add_paragraph()
    r1 = p.add_run("加粗")
    r1.bold = True
    r2 = p.add_run(" 斜体")
    r2.italic = True
    r3 = p.add_run(" 14pt")
    r3.font.size = Pt(14)
    doc.save(OUT)
    doc2 = Document(str(OUT))
    runs = doc2.paragraphs[0].runs
    assert runs[0].bold is True
    assert runs[1].italic is True
    assert runs[2].font.size == Pt(14)
    print("text=", doc2.paragraphs[0].text)
    print("PASS")


if __name__ == "__main__":
    main()

"""打开 fixtures 中的 docx，打印全部非空段落。"""
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "sample_read.docx"


def ensure_fixture() -> None:
    if SRC.exists():
        return
    SRC.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_heading("读取样例", level=1)
    doc.add_paragraph("Alpha 段落")
    doc.add_paragraph("Beta 段落")
    doc.save(SRC)


def main() -> None:
    ensure_fixture()
    doc = Document(str(SRC))
    lines = [p.text for p in doc.paragraphs if p.text.strip()]
    assert "读取样例" in lines
    assert "Alpha 段落" in lines
    for i, t in enumerate(lines):
        print(f"{i}: {t}")
    print("PASS")


if __name__ == "__main__":
    main()

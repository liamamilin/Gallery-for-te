"""读写文档 core_properties（标题、作者、主题）。"""
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "props.docx"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_paragraph("属性演示正文")
    cp = doc.core_properties
    cp.title = "Gallery Demo"
    cp.author = "gallery-bot"
    cp.subject = "python-docx"
    doc.save(OUT)
    doc2 = Document(str(OUT))
    cp2 = doc2.core_properties
    print(f"title={cp2.title!r} author={cp2.author!r} subject={cp2.subject!r}")
    assert cp2.title == "Gallery Demo"
    assert cp2.author == "gallery-bot"
    assert cp2.subject == "python-docx"
    print("PASS")


if __name__ == "__main__":
    main()

"""从零创建一份含标题与段落的 docx，并写到 fixtures/。"""
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "created_simple.docx"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    doc.add_heading("操作案例库演示", level=1)
    doc.add_paragraph("这是用 python-docx 创建的第一段正文。")
    doc.add_paragraph("第二段：用于校验段落数量与文本内容。")
    doc.save(OUT)
    assert OUT.exists() and OUT.stat().st_size > 1000
    reopened = Document(str(OUT))
    texts = [p.text for p in reopened.paragraphs if p.text.strip()]
    assert texts[0] == "操作案例库演示"
    assert len(texts) >= 3
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")
    print(f"paragraphs={len(texts)}")
    print("PASS")


if __name__ == "__main__":
    main()

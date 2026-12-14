"""创建 2x3 表格并填充单元格文本。"""
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "table_write.docx"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    table = doc.add_table(rows=2, cols=3)
    table.style = "Table Grid"
    data = [["姓名", "角色", "分数"], ["小明", "开发", "95"]]
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            table.cell(r, c).text = val
    doc.save(OUT)
    doc2 = Document(str(OUT))
    assert len(doc2.tables) == 1
    assert doc2.tables[0].cell(0, 0).text.strip() == "姓名"
    assert doc2.tables[0].cell(1, 2).text.strip() == "95"
    print(f"rows={len(doc2.tables[0].rows)} cols={len(doc2.tables[0].columns)}")
    print("PASS")


if __name__ == "__main__":
    main()

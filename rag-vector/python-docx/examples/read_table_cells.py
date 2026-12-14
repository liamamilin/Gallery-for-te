"""读取表格全部单元格，打平成二维列表。"""
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "table_read.docx"


def ensure() -> None:
    if SRC.exists():
        return
    SRC.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    t = doc.add_table(rows=2, cols=2)
    t.cell(0, 0).text = "A1"
    t.cell(0, 1).text = "B1"
    t.cell(1, 0).text = "A2"
    t.cell(1, 1).text = "B2"
    doc.save(SRC)


def main() -> None:
    ensure()
    doc = Document(str(SRC))
    grid = [[cell.text.strip() for cell in row.cells] for row in doc.tables[0].rows]
    print(grid)
    assert grid == [["A1", "B1"], ["A2", "B2"]]
    print("PASS")


if __name__ == "__main__":
    main()

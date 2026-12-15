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

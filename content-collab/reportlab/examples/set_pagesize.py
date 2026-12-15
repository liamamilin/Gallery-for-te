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

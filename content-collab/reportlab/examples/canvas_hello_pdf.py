from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "hello.pdf"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(OUT))
    c.drawString(100, 750, "Hello ReportLab")
    c.save()
    assert OUT.stat().st_size > 200
    print("wrote pdf")
    print("PASS")
if __name__ == "__main__":
    main()

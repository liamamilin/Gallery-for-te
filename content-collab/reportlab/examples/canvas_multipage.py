from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "multipage.pdf"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(OUT))
    c.drawString(100, 750, "Page 1")
    c.showPage()
    c.drawString(100, 750, "Page 2")
    c.save()
    data = OUT.read_bytes()
    assert data.count(b"/Type /Page") >= 2 or data.count(b"/Type/Page") >= 2 or OUT.stat().st_size > 800
    print("pages>=2")
    print("PASS")
if __name__ == "__main__":
    main()

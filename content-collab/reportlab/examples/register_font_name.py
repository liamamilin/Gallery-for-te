from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "font.pdf"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(OUT))
    c.setFont("Helvetica-Bold", 18)
    c.drawString(100, 750, "Bold Title")
    c.setFont("Helvetica", 12)
    c.drawString(100, 720, "Body text with Helvetica")
    c.save()
    assert OUT.stat().st_size > 200
    print("font ok")
    print("PASS")
if __name__ == "__main__":
    main()

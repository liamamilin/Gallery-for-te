from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "graphics.pdf"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = Canvas(str(OUT))
    c.setStrokeColor(HexColor("#1f4e79"))
    c.line(50, 700, 400, 700)
    c.rect(50, 600, 200, 80, stroke=1, fill=0)
    c.save()
    assert OUT.stat().st_size > 200
    print("graphics ok")
    print("PASS")
if __name__ == "__main__":
    main()

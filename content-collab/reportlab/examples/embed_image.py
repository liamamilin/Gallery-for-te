from pathlib import Path
from PIL import Image as PILImage
from reportlab.pdfgen.canvas import Canvas
ROOT = Path(__file__).resolve().parents[1]
PNG = ROOT / "fixtures" / "embed.png"
OUT = ROOT / "fixtures" / "with_image.pdf"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    PILImage.new("RGB", (120, 60), (40, 120, 200)).save(PNG)
    c = Canvas(str(OUT))
    c.drawImage(str(PNG), 100, 650, width=200, height=100)
    c.drawString(100, 630, "image above")
    c.save()
    assert OUT.stat().st_size > 500
    print("image embedded")
    print("PASS")
if __name__ == "__main__":
    main()

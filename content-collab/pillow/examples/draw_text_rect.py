from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "draw.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (200, 100), (245, 245, 245))
    draw = ImageDraw.Draw(img)
    draw.rectangle((20, 20, 180, 80), outline=(30, 100, 200), width=3)
    draw.text((40, 40), "Hello Pillow", fill=(20, 20, 20))
    img.save(OUT)
    assert OUT.stat().st_size > 100
    print("draw ok")
    print("PASS")
if __name__ == "__main__":
    main()

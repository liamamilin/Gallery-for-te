from pathlib import Path
from PIL import Image, ImageFilter
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "blur.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (80, 80), (255, 0, 0))
    for x in range(0, 80, 10):
        for y in range(80):
            img.putpixel((x, y), (0, 255, 0))
    out = img.filter(ImageFilter.GaussianBlur(radius=2))
    out.save(OUT)
    assert out.size == img.size
    print("blur ok")
    print("PASS")
if __name__ == "__main__":
    main()

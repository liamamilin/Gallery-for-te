from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "src.png"
OUT = ROOT / "fixtures" / "out.jpg"
def main():
    SRC.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGBA", (100, 60), (255, 100, 50, 255)).save(SRC)
    img = Image.open(SRC).convert("RGB")
    img.save(OUT, quality=90)
    got = Image.open(OUT)
    assert got.format == "JPEG"
    print(f"format={got.format}")
    print("PASS")
if __name__ == "__main__":
    main()

from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "thumb.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (200, 150), (40, 40, 120))
    img.thumbnail((64, 64))
    img.save(OUT)
    assert max(img.size) <= 64
    print("thumb<=64")
    print("PASS")
if __name__ == "__main__":
    main()

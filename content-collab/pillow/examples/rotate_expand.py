from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "rotated.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (100, 60), (200, 100, 50))
    out = img.rotate(45, expand=True, fillcolor=(255, 255, 255))
    out.save(OUT)
    assert out.size[0] > 100 or out.size[1] > 60
    print("rotated expanded")
    print("PASS")
if __name__ == "__main__":
    main()

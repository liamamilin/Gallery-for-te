from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "solid.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (160, 90), (30, 144, 255))
    img.save(OUT)
    got = Image.open(OUT)
    assert got.size == (160, 90)
    print(f"size={got.size[0]}x{got.size[1]}")
    print("PASS")
if __name__ == "__main__":
    main()

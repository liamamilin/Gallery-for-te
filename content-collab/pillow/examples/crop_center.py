from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "cropped.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (120, 80), (80, 80, 80))
    left = (120 - 64) // 2; top = (80 - 64) // 2
    out = img.crop((left, top, left + 64, top + 64))
    out.save(OUT)
    assert out.size == (64, 64)
    print(f"size={out.size[0]}x{out.size[1]}")
    print("PASS")
if __name__ == "__main__":
    main()

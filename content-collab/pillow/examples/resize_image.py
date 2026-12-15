from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "resized.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (160, 90), (10, 20, 30))
    out = img.resize((80, 45), Image.Resampling.LANCZOS)
    out.save(OUT)
    assert out.size == (80, 45)
    print(f"size={out.size[0]}x{out.size[1]}")
    print("PASS")
if __name__ == "__main__":
    main()

from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "composite.png"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    base = Image.new("RGBA", (120, 80), (20, 20, 40, 255))
    overlay = Image.new("RGBA", (60, 40), (255, 80, 0, 128))
    base.paste(overlay, (30, 20), overlay)
    rgb = base.convert("RGB")
    rgb.save(OUT)
    assert rgb.size == (120, 80)
    print("composite ok")
    print("PASS")
if __name__ == "__main__":
    main()

from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "rect.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("200px", "120px"))
    dwg.add(dwg.rect(insert=(20, 20), size=(160, 80), fill="#2a6fdb"))
    dwg.save()
    assert "<rect" in OUT.read_text(encoding="utf-8")
    print("has rect")
    print("PASS")
if __name__ == "__main__":
    main()

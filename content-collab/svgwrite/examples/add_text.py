from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "text.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("300px", "80px"))
    dwg.add(dwg.text("svgwrite Gallery", insert=(20, 50), fill="#111", font_size="20px"))
    dwg.save()
    assert "svgwrite Gallery" in OUT.read_text(encoding="utf-8")
    print("has text")
    print("PASS")
if __name__ == "__main__":
    main()

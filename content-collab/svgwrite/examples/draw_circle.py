from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "circle.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("200px", "200px"))
    dwg.add(dwg.circle(center=(100, 100), r=60, fill="#e67e22", stroke="#333", stroke_width=2))
    dwg.save()
    assert "<circle" in OUT.read_text(encoding="utf-8")
    print("has circle")
    print("PASS")
if __name__ == "__main__":
    main()

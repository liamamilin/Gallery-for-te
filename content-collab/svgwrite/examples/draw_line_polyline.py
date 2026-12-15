from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "lines.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("240px", "120px"))
    dwg.add(dwg.line(start=(10, 10), end=(200, 10), stroke="black"))
    dwg.add(dwg.polyline(points=[(10, 100), (60, 40), (120, 90), (200, 30)],
                         fill="none", stroke="#c0392b", stroke_width=2))
    dwg.save()
    text = OUT.read_text(encoding="utf-8")
    assert "<line" in text and "polyline" in text
    print("has line polyline")
    print("PASS")
if __name__ == "__main__":
    main()

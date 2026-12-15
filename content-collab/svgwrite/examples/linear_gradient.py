from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "gradient.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("200px", "100px"))
    grad = dwg.linearGradient(id="g1", x1="0%", y1="0%", x2="100%", y2="0%")
    grad.add_stop_color(0, color="#3498db")
    grad.add_stop_color(1, color="#e74c3c")
    dwg.defs.add(grad)
    dwg.add(dwg.rect(insert=(10, 20), size=(180, 60), fill="url(#g1)"))
    dwg.save()
    assert "linearGradient" in OUT.read_text(encoding="utf-8")
    print("has gradient")
    print("PASS")
if __name__ == "__main__":
    main()

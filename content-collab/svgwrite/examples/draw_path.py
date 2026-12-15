from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "path.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("220px", "120px"))
    dwg.add(dwg.path(d="M10,60 C40,10 80,110 110,60 S180,10 210,60",
                     fill="none", stroke="#16a085", stroke_width=3))
    dwg.save()
    assert "<path" in OUT.read_text(encoding="utf-8")
    print("has path")
    print("PASS")
if __name__ == "__main__":
    main()

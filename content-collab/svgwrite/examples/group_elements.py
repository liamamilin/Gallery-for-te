from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "group.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("200px", "120px"))
    g = dwg.g(id="icons")
    g.add(dwg.rect(insert=(10, 10), size=(40, 40), fill="#3498db"))
    g.add(dwg.circle(center=(100, 30), r=20, fill="#2ecc71"))
    dwg.add(g)
    dwg.save()
    assert "<g" in OUT.read_text(encoding="utf-8")
    print("has group")
    print("PASS")
if __name__ == "__main__":
    main()

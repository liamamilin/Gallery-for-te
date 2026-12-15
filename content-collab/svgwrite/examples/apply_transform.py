from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "transform.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("200px", "200px"))
    dwg.add(dwg.rect(insert=(0, 0), size=(60, 30), fill="#9b59b6",
                     transform="translate(40,40) rotate(25)"))
    dwg.save()
    assert "transform" in OUT.read_text(encoding="utf-8")
    print("has transform")
    print("PASS")
if __name__ == "__main__":
    main()

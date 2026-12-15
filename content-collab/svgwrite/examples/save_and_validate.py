from pathlib import Path
import svgwrite
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "validated.svg"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    dwg = svgwrite.Drawing(str(OUT), size=("120px", "80px"), profile="full")
    dwg.add(dwg.rect(insert=(5, 5), size=(110, 70), fill="#ecf0f1", stroke="#333"))
    dwg.save()
    text = OUT.read_text(encoding="utf-8")
    assert "<svg" in text and "</svg>" in text
    print("svg valid root")
    print("PASS")
if __name__ == "__main__":
    main()

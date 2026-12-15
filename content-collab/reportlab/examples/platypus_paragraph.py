from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "para.pdf"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUT))
    styles = getSampleStyleSheet()
    story = [Paragraph("ReportLab <b>Paragraph</b> demo", styles["Title"]),
             Spacer(1, 12),
             Paragraph("A short body paragraph for the gallery case.", styles["Normal"])]
    doc.build(story)
    assert OUT.stat().st_size > 500
    print("paragraph pdf")
    print("PASS")
if __name__ == "__main__":
    main()

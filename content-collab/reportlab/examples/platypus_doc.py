from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "doc.pdf"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Quarterly Report", styles["Title"]),
        Spacer(1, 16),
        Paragraph("Summary of content collaboration gallery cases.", styles["Normal"]),
        Spacer(1, 12),
        Table([["Case", "Status"], ["PDF", "OK"], ["Table", "OK"]]),
    ]
    SimpleDocTemplate(str(OUT)).build(story)
    assert OUT.stat().st_size > 800
    print("doc built")
    print("PASS")
if __name__ == "__main__":
    main()

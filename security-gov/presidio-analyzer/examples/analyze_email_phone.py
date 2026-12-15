"""用 AnalyzerEngine 检测 EMAIL 与 PHONE_NUMBER。"""
from _gallery_runtime import make_analyzer

def main() -> None:
    analyzer = make_analyzer()
    text = "Contact Ada at ada@example.com or +1-202-555-0188."
    results = analyzer.analyze(text=text, language="en", entities=["EMAIL_ADDRESS", "PHONE_NUMBER"])
    types = sorted({r.entity_type for r in results})
    print(types)
    print([(r.entity_type, text[r.start:r.end]) for r in results])
    assert "EMAIL_ADDRESS" in types and "PHONE_NUMBER" in types
    print("PASS")

if __name__ == "__main__":
    main()

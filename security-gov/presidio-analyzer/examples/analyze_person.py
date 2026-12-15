"""检测 PERSON 实体（依赖 spaCy NER）。"""
from _gallery_runtime import make_analyzer

def main() -> None:
    analyzer = make_analyzer()
    text = "Patient John Smith visited the clinic."
    results = analyzer.analyze(text=text, language="en", entities=["PERSON"])
    print([(r.entity_type, text[r.start:r.end], round(r.score, 3)) for r in results])
    assert any(r.entity_type == "PERSON" for r in results)
    print("PASS")

if __name__ == "__main__":
    main()

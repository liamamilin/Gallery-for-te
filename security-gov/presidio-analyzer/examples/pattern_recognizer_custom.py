"""用 PatternRecognizer 正则识别工单号。"""
from presidio_analyzer import Pattern, PatternRecognizer
from _gallery_runtime import make_analyzer

def main() -> None:
    recognizer = PatternRecognizer(
        supported_entity="TICKET_ID",
        patterns=[Pattern(name="ticket", regex=r"TICKET-\d{4}", score=0.9)],
        name="ticket_recognizer",
    )
    analyzer = make_analyzer()
    analyzer.registry.add_recognizer(recognizer)
    text = "Please update TICKET-2048 before release."
    results = analyzer.analyze(text=text, language="en", entities=["TICKET_ID"])
    print([(text[r.start:r.end], r.score) for r in results])
    assert any(text[r.start:r.end] == "TICKET-2048" for r in results)
    print("PASS")

if __name__ == "__main__":
    main()

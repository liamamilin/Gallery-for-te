"""检查 RecognizerResult 的 start/end/score/entity_type。"""
from _gallery_runtime import make_analyzer

def main() -> None:
    analyzer = make_analyzer()
    text = "Write to carol@example.com please."
    results = analyzer.analyze(text=text, language="en", entities=["EMAIL_ADDRESS"])
    assert results
    r = results[0]
    span = text[r.start:r.end]
    print({"entity_type": r.entity_type, "start": r.start, "end": r.end, "score": r.score, "span": span})
    assert r.entity_type == "EMAIL_ADDRESS" and "@" in span and 0 <= r.score <= 1
    print("PASS")

if __name__ == "__main__":
    main()

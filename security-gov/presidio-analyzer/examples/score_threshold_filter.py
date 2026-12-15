"""提高 score_threshold 过滤低置信结果。"""
from _gallery_runtime import make_analyzer

def main() -> None:
    analyzer = make_analyzer()
    text = "Email bob@example.org about the invoice."
    low = analyzer.analyze(text=text, language="en", score_threshold=0.0)
    high = analyzer.analyze(text=text, language="en", score_threshold=0.8)
    print("low", len(low), "high", len(high))
    assert len(high) <= len(low)
    assert any(r.entity_type == "EMAIL_ADDRESS" for r in high)
    print("PASS")

if __name__ == "__main__":
    main()

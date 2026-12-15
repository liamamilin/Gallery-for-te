"""对多段文本批量 analyze。"""
from _gallery_runtime import make_analyzer

def main() -> None:
    analyzer = make_analyzer()
    texts = ["a@example.com", "no pii here", "Call +1-415-555-2671 now"]
    batch = [analyzer.analyze(text=t, language="en") for t in texts]
    counts = [len(r) for r in batch]
    print(counts)
    assert counts[0] >= 1 and counts[2] >= 1
    print("PASS")

if __name__ == "__main__":
    main()

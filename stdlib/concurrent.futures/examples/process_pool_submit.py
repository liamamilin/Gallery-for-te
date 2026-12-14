"""ProcessPoolExecutor.submit：提交可 pickle 的顶层函数并取 Future.result。"""
from concurrent.futures import ProcessPoolExecutor, as_completed


def score_doc(pair: tuple[str, str]) -> dict:
    q, doc = pair
    overlap = len(set(q.lower()) & set(doc.lower()))
    return {"q": q, "doc": doc, "score": overlap}


def main() -> None:
    pairs = [("ai", "AI agent"), ("rag", "vector rag"), ("tool", "tool call")]
    with ProcessPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(score_doc, p) for p in pairs]
        rows = [f.result() for f in as_completed(futs)]
    print(rows)
    assert len(rows) == 3 and all("score" in r for r in rows)
    print("PASS")


if __name__ == "__main__":
    main()

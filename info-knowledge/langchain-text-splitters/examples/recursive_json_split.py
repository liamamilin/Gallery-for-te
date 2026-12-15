"""RecursiveJsonSplitter。"""
from langchain_text_splitters import RecursiveJsonSplitter

DATA = {
    "users": [{"id": i, "name": f"u{i}", "bio": "x" * 20} for i in range(12)]
}


def main() -> None:
    import json as _json

    splitter = RecursiveJsonSplitter(max_chunk_size=200)
    # convert_lists=True 才能把大列表拆成多块
    chunks = splitter.split_json(json_data=DATA, convert_lists=True)
    if chunks and isinstance(chunks[0], dict):
        texts = [_json.dumps(c, ensure_ascii=False) for c in chunks]
    else:
        texts = list(chunks)
    print(f"n={len(texts)}")
    print(texts[0][:80])
    assert len(texts) >= 2
    print("PASS")


if __name__ == "__main__":
    main()

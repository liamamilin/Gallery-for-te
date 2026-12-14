"""ThreadPoolExecutor.map：保序批量映射。"""
from concurrent.futures import ThreadPoolExecutor


def normalize(doc: str) -> str:
    return doc.strip().lower()


def main() -> None:
    docs = ["  Hello ", "WORLD", " Agent "]
    with ThreadPoolExecutor() as ex:
        out = list(ex.map(normalize, docs))
    print(out)
    assert out == ["hello", "world", "agent"]
    print("PASS")


if __name__ == "__main__":
    main()

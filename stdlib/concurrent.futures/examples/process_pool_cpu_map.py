"""ProcessPoolExecutor.map：CPU 密集字符计数（绕开 GIL）。"""
from concurrent.futures import ProcessPoolExecutor


def count_chars(text: str) -> int:
    # 纯 Python 循环，适合展示进程池收益场景
    n = 0
    for ch in text * 2000:
        if ch.isalnum():
            n += 1
    return n


def main() -> None:
    chunks = ["abc12", "hello", "LLM-Agent", "xyz"]
    with ProcessPoolExecutor(max_workers=2) as ex:
        counts = list(ex.map(count_chars, chunks))
    print("counts:", counts)
    assert len(counts) == 4 and all(c > 0 for c in counts)
    print("PASS")


if __name__ == "__main__":
    main()

"""同一批文本在不同 tiktoken 编码下的 token 数对比。

运行：python examples/compare_encodings_on_text.py
首次需联网下载各编码的 BPE 文件。
"""

from __future__ import annotations

import tiktoken

ENCODINGS = ["r50k_base", "p50k_base", "cl100k_base", "o200k_base"]

TEXTS = {
    "英文": "Tokenization splits text into smaller units called tokens.",
    "中文": "分词器会把文本切成更小的单位，这些单位叫做 token。",
    "日文": "トークナイザーはテキストを小さな単位に分割します。",
    "Python 代码": "def fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\n",
    "emoji": "好的 👍🏽🎉 谢谢",
    "长数字": "1234567890123456789012345",
}


def main() -> None:
    encs = {name: tiktoken.get_encoding(name) for name in ENCODINGS}

    print("词表大小：", {n: e.n_vocab for n, e in encs.items()})
    print()

    header = f"{'文本':<12}" + "".join(f"{n:>13}" for n in ENCODINGS)
    print(header)
    totals = {n: 0 for n in ENCODINGS}
    for label, text in TEXTS.items():
        counts = {n: len(e.encode_ordinary(text)) for n, e in encs.items()}
        for n, c in counts.items():
            totals[n] += c
        print(f"{label:<10}" + "".join(f"{counts[n]:>13}" for n in ENCODINGS))
    print(f"{'合计':<10}" + "".join(f"{totals[n]:>13}" for n in ENCODINGS))

    base = totals["cl100k_base"]
    print("\n相对 cl100k_base 的比例：")
    for n in ENCODINGS:
        print(f"  {n:<12} {totals[n] / base:.2f}x")

    # 同一句话，不同编码得到的 token id 完全不同——id 不能跨编码混用
    s = "hello world"
    print("\n'hello world' 的 token id：")
    for n, e in encs.items():
        print(f"  {n:<12} {e.encode(s)}")


if __name__ == "__main__":
    main()

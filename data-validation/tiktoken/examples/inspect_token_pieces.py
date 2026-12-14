"""查看一段文本被切成哪些 token：字节片段、token id、在原字符串中的起始位置。

运行：python examples/inspect_token_pieces.py
"""

from __future__ import annotations

import tiktoken


def show(enc: tiktoken.Encoding, text: str) -> None:
    tokens = enc.encode_ordinary(text)
    # decode_with_offsets：每个 token 在“字符串”（不是字节）里的起始下标
    decoded, offsets = enc.decode_with_offsets(tokens)
    assert decoded == text
    pieces = enc.decode_tokens_bytes(tokens)  # 每个 token 的原始字节
    ends = offsets[1:] + [len(text)]

    print(f"\n文本 {text!r}  ({enc.name}, {len(tokens)} tokens)")
    print(f"{'#':>2} {'id':>7} {'起':>3} {'止':>3}  {'字节':<24} 覆盖的字符")
    for i, (tid, piece, s, e) in enumerate(zip(tokens, pieces, offsets, ends)):
        # 若 token 只含字符的一部分字节，s==e 或与相邻 token 共享同一字符
        print(f"{i:>2} {tid:>7} {s:>3} {e:>3}  {piece!r:<24} {text[s:e]!r}")


def main() -> None:
    enc = tiktoken.get_encoding("cl100k_base")

    show(enc, "hello world")
    show(enc, " world")  # 前导空格会并入 token：' world' 与 'world' 是不同 token
    show(enc, "12345678")  # cl100k 把数字按最多 3 位一组切
    show(enc, "你好，世界")

    # 单个字符串 -> 单个 token id（必须恰好是一个 token，否则抛 KeyError）
    print("\nencode_single_token('hello') =", enc.encode_single_token("hello"))
    print("encode_single_token(' world') =", enc.encode_single_token(" world"))
    try:
        enc.encode_single_token("hello world")
    except KeyError:
        print("encode_single_token('hello world') -> KeyError（它不是单个 token）")

    # 词表里的 token 总数与字节值
    print("\n词表 token 数 =", enc.n_vocab, "；前 3 个 token 字节 =", enc.token_byte_values()[:3])


if __name__ == "__main__":
    main()

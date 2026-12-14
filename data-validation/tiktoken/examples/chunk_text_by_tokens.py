"""按 token 数把长文本切成带重叠的块，且保证每块都是完整的 UTF-8 字符。

运行：python examples/chunk_text_by_tokens.py
"""

from __future__ import annotations

import tiktoken


def chunk_by_tokens(
    enc: tiktoken.Encoding, text: str, max_tokens: int, overlap: int = 0
) -> list[dict]:
    """返回 [{'text', 'start', 'end', 'n_tokens'}]，start/end 为 token 下标（end 不含）。"""
    if max_tokens <= 0 or not 0 <= overlap < max_tokens:
        raise ValueError("需要 max_tokens > 0 且 0 <= overlap < max_tokens")

    tokens = enc.encode_ordinary(text)
    pieces = enc.decode_tokens_bytes(tokens)
    n = len(tokens)
    # ok[i] 为真表示“在第 i 个 token 之前切”不会把一个 UTF-8 字符劈成两半：
    # 条件是第 i 个 token 的首字节不是 UTF-8 续字节（0x80~0xBF）
    ok = [not (0x80 <= p[0] < 0xC0) for p in pieces] + [True]

    chunks: list[dict] = []
    start = 0
    while start < n:
        end = min(start + max_tokens, n)
        while end > start and not ok[end]:
            end -= 1
        if end == start:
            raise ValueError("max_tokens 太小，容不下一个完整字符")
        chunks.append(
            {
                "text": b"".join(pieces[start:end]).decode("utf-8"),
                "start": start,
                "end": end,
                "n_tokens": end - start,
            }
        )
        if end == n:
            break
        nxt = max(end - overlap, start + 1)  # 必须前进
        while not ok[nxt]:
            nxt += 1
        start = nxt
    return chunks


def main() -> None:
    enc = tiktoken.get_encoding("cl100k_base")
    text = (
        "第一章 为什么要按 token 切块。大模型的上下文窗口以 token 计量，"
        "而不是字符数。中文、emoji 与代码的 token 密度各不相同 🙂🙂，"
        "所以只按字符数切块会让有的块太大、有的块太小。"
        "第二章 重叠的作用。相邻块保留一小段重叠，可以让跨块边界的句子不丢上下文。"
    )
    total = len(enc.encode_ordinary(text))
    print(f"原文 {len(text)} 字符 / {total} tokens")

    max_tokens, overlap = 24, 4
    chunks = chunk_by_tokens(enc, text, max_tokens, overlap)
    print(f"\nmax_tokens={max_tokens}, overlap={overlap} -> {len(chunks)} 块")
    for i, c in enumerate(chunks):
        # 注意：块的 token 数按“切片”计量；单独重新编码块文本，计数可能略有出入
        re_n = len(enc.encode_ordinary(c["text"]))
        print(f"#{i} tokens[{c['start']}:{c['end']}] 切片={c['n_tokens']} 重新编码={re_n}  {c['text']!r}")
        assert c["n_tokens"] <= max_tokens
        assert "\ufffd" not in c["text"]

    # 无重叠时，拼接所有块应等于原文
    plain = chunk_by_tokens(enc, text, max_tokens, overlap=0)
    assert "".join(c["text"] for c in plain) == text
    print(f"\noverlap=0 时 {len(plain)} 块，拼接后与原文完全一致")


if __name__ == "__main__":
    main()

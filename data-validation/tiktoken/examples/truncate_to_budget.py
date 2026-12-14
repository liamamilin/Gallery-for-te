"""把文本截断到 token 预算内：保留开头 / 结尾 / 两端，并避免截出乱码。

运行：python examples/truncate_to_budget.py
"""

from __future__ import annotations

import tiktoken

ELLIPSIS = "……"


def naive_head(enc: tiktoken.Encoding, text: str, budget: int) -> str:
    """直觉写法：取前 budget 个 token 再 decode。切在多字节字符中间会出现 U+FFFD。"""
    return enc.decode(enc.encode_ordinary(text)[:budget])


def head(enc: tiktoken.Encoding, text: str, budget: int) -> str:
    """保留开头：在字节层面截断，丢掉末尾不完整的 UTF-8 字符。"""
    raw = enc.decode_bytes(enc.encode_ordinary(text)[:budget])
    return raw.decode("utf-8", errors="ignore")


def tail(enc: tiktoken.Encoding, text: str, budget: int) -> str:
    """保留结尾：丢掉开头不完整的 UTF-8 字符。"""
    tokens = enc.encode_ordinary(text)
    raw = enc.decode_bytes(tokens[-budget:] if budget > 0 else [])
    return raw.decode("utf-8", errors="ignore")


def head_tail(enc: tiktoken.Encoding, text: str, budget: int) -> str:
    """头尾各留一半，中间用省略号占位；总 token 数不超过 budget。"""
    tokens = enc.encode_ordinary(text)
    if len(tokens) <= budget:
        return text
    mark_cost = len(enc.encode_ordinary(ELLIPSIS))
    room = max(budget - mark_cost, 0)
    front = room - room // 2
    back = room // 2
    front_txt = enc.decode_bytes(tokens[:front]).decode("utf-8", errors="ignore")
    back_txt = enc.decode_bytes(tokens[len(tokens) - back :] if back else []).decode(
        "utf-8", errors="ignore"
    )
    return front_txt + ELLIPSIS + back_txt


def count(enc: tiktoken.Encoding, text: str) -> int:
    return len(enc.encode_ordinary(text))


def main() -> None:
    enc = tiktoken.get_encoding("cl100k_base")
    text = (
        "Token 预算决定了一次请求最多能塞进多少内容。"
        "把长文档放进提示词之前，先数一数，再决定保留哪一部分。"
        "🙂🙂🙂 表情符号常被拆成多个 token。"
    )
    total = count(enc, text)
    print(f"原文 {len(text)} 字符 / {total} tokens")

    # 1) 找出朴素截断第一次产生乱码的预算
    bad = next(n for n in range(1, total) if "\ufffd" in naive_head(enc, text, n))
    print(f"\n预算={bad}：朴素截断 -> {naive_head(enc, text, bad)!r}（出现 U+FFFD）")
    safe = head(enc, text, bad)
    print(f"预算={bad}：安全截断 -> {safe!r}（{count(enc, safe)} tokens）")
    assert "\ufffd" not in safe and count(enc, safe) <= bad

    # 2) 三种保留策略
    budget = 20
    for name, fn in [("保留开头", head), ("保留结尾", tail), ("头尾各半", head_tail)]:
        out = fn(enc, text, budget)
        n = count(enc, out)
        print(f"\n[{name}] 预算 {budget} -> {n} tokens\n  {out!r}")
        assert "\ufffd" not in out
        # 去掉字节后重新编码，BPE 合并可能略有变化；这里实测不应超预算
        assert n <= budget, (name, n)

    # 3) 预算足够时原样返回
    assert head_tail(enc, text, total + 5) == text
    print("\n预算大于原文时原样返回：OK")


if __name__ == "__main__":
    main()

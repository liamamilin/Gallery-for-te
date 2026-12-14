"""特殊 token：默认拒绝、显式放行、当作普通文本三种处理方式。

运行：python examples/special_tokens_handling.py
"""

from __future__ import annotations

import tiktoken

EOT = "<|endoftext|>"


def main() -> None:
    enc = tiktoken.get_encoding("cl100k_base")
    text = f"第一段{EOT}第二段"

    print("cl100k_base 的特殊 token：", sorted(enc.special_tokens_set))
    print("eot_token id =", enc.eot_token)
    print("100257 是特殊 token？", enc.is_special_token(100257))

    # 1) 默认：文本里出现特殊 token 字样 -> ValueError（防止用户输入伪造控制符）
    try:
        enc.encode(text)
    except ValueError as e:
        print("\n[默认] ValueError:", str(e).splitlines()[0])

    # 2) 显式放行：字样被编码成单个特殊 token
    ids = enc.encode(text, allowed_special={EOT})
    print("\n[allowed_special={EOT}]", ids)
    assert enc.eot_token in ids

    ids_all = enc.encode(text, allowed_special="all")
    assert ids_all == ids
    print("[allowed_special='all'] 结果相同")

    # 3) 当作普通文本：拆成多个普通 token
    ids_plain = enc.encode(text, disallowed_special=())
    ids_ord = enc.encode_ordinary(text)
    assert ids_plain == ids_ord and enc.eot_token not in ids_plain
    print(f"\n[disallowed_special=()] {len(ids_plain)} 个 token，不含 {enc.eot_token}")
    print("   片段：", [b.decode("utf-8", "replace") for b in enc.decode_tokens_bytes(ids_plain)])

    # 4) 只放行一部分特殊 token，其余仍然拒绝
    fim = "<|fim_prefix|>"
    try:
        enc.encode(f"{EOT}{fim}", allowed_special={EOT})
    except ValueError as e:
        print("\n[只放行 EOT，遇到 fim_prefix]", str(e).splitlines()[0])

    # 5) 解码特殊 token id
    print("\ndecode([eot]) =", repr(enc.decode([enc.eot_token])))

    # 实用建议：对不可信的用户输入做计数 -> encode_ordinary；
    # 自己拼模板、需要真正的控制符 -> allowed_special 只放行你明确要用的
    print("\n计数用户输入（不可信）：", len(enc.encode_ordinary(text)), "tokens")


if __name__ == "__main__":
    main()

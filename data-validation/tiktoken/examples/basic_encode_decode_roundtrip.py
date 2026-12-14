"""encode / decode 往返，并演示 token 切在 UTF-8 字符中间时的解码行为。

运行：python examples/basic_encode_decode_roundtrip.py
"""

from __future__ import annotations

import tiktoken


def main() -> None:
    enc = tiktoken.get_encoding("o200k_base")

    samples = {
        "英文": "hello world",
        "中文": "你好，世界",
        "emoji": "收到 👍🏽 谢谢",
        "代码": "def add(a, b):\n    return a + b\n",
    }

    for label, text in samples.items():
        tokens = enc.encode(text)
        back = enc.decode(tokens)
        assert back == text, f"往返失败：{label}"
        print(f"[{label}] {text!r}")
        print(f"   tokens({len(tokens)}) = {tokens}")
        print(f"   往返一致 = {back == text}")

    # 单个 token 对应的字节：中文/emoji 常被拆成多个 token，单个 token 可能不是完整字符
    text = "👍🏽"
    tokens = enc.encode(text)
    print(f"\n{text!r} -> {tokens}")
    for t in tokens:
        print(f"   token {t}: bytes={enc.decode_single_token_bytes(t)!r}")

    # 只解码前 n 个 token，若恰好切在字符中间：
    #   decode(errors='replace')（默认）会出现替换符 U+FFFD
    #   decode(errors='strict') 会抛 UnicodeDecodeError
    #   decode_bytes 总能拿到原始字节
    for n in range(1, len(tokens)):
        part = tokens[:n]
        print(f"\n只解码前 {n} 个 token：")
        print("   decode(默认 replace) =", repr(enc.decode(part)))
        print("   decode_bytes         =", enc.decode_bytes(part))
        try:
            enc.decode(part, errors="strict")
            print("   strict 解码成功")
        except UnicodeDecodeError as e:
            print("   strict 解码失败：", type(e).__name__)

    # 把所有 token 拼回来则一定是合法 UTF-8
    assert enc.decode(tokens) == text


if __name__ == "__main__":
    main()

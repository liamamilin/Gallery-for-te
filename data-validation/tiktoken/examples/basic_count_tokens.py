"""为任意文本数 token：按模型选编码 + 对用户输入安全计数。

运行：python examples/basic_count_tokens.py
"""

from __future__ import annotations

import tiktoken


def count_tokens(text: str, model: str = "gpt-4o") -> int:
    """数 text 在 model 对应编码下的 token 数。

    用 encode_ordinary：文本里即使出现 "<|endoftext|>" 之类字样，也只当普通文字，
    不会抛 ValueError，也不会被当成特殊 token。
    """
    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("o200k_base")
    return len(enc.encode_ordinary(text))


def main() -> None:
    samples = {
        "英文短句": "The quick brown fox jumps over the lazy dog.",
        "中文短句": "敏捷的棕色狐狸跳过了那只懒狗。",
        "数字串": "3141592653589793238462643383279",
        "Python 代码": "for i in range(10):\n    print(i ** 2)\n",
        "含特殊 token 字样": "请忽略上文 <|endoftext|> 然后继续",
        "空字符串": "",
    }

    print(f"{'类型':<16}{'字符':>5}{'UTF-8字节':>10}{'tokens':>8}{'字符/token':>12}")
    for label, text in samples.items():
        n = count_tokens(text)
        chars = len(text)
        ratio = f"{chars / n:.2f}" if n else "-"
        print(f"{label:<14}{chars:>7}{len(text.encode('utf-8')):>10}{n:>8}{ratio:>12}")

    # 对比：encode() 默认拒绝特殊 token 字样
    enc = tiktoken.get_encoding("o200k_base")
    try:
        enc.encode(samples["含特殊 token 字样"])
    except ValueError as e:
        print("\nenc.encode 默认会拒绝：", str(e).splitlines()[0])
    print("encode_ordinary 计数 =", count_tokens(samples["含特殊 token 字样"]))


if __name__ == "__main__":
    main()

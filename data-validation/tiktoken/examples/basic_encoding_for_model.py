"""按模型名选出 tiktoken 编码，并为未知模型提供兜底。

运行：python examples/basic_encoding_for_model.py
首次使用某个编码需联网下载 BPE 文件（之后读本地缓存）。
"""

from __future__ import annotations

import tiktoken

# 兜底编码：新一代 OpenAI 模型（gpt-4o / gpt-4.1 / gpt-5 / o 系列）使用 o200k_base
FALLBACK_ENCODING = "o200k_base"


def encoding_name_for(model: str) -> tuple[str, str]:
    """返回 (编码名, 来源)。来源说明是官方映射命中还是兜底。"""
    try:
        return tiktoken.encoding_name_for_model(model), "官方映射"
    except KeyError:
        return FALLBACK_ENCODING, f"未知模型，兜底 {FALLBACK_ENCODING}"


def get_encoding_for(model: str) -> tiktoken.Encoding:
    name, _ = encoding_name_for(model)
    return tiktoken.get_encoding(name)


def main() -> None:
    models = [
        "gpt-4o",                       # 精确匹配
        "gpt-4o-mini-2024-07-18",       # 前缀匹配 gpt-4o-
        "gpt-4.1",
        "gpt-5",
        "o3",
        "gpt-4",
        "gpt-3.5-turbo",
        "text-embedding-3-small",       # 嵌入模型同样有映射
        "claude-sonnet-4",              # 非 OpenAI 模型：映射里没有
        "my-private-model",
    ]
    print(f"{'模型':<26}{'编码':<14}来源")
    for m in models:
        name, why = encoding_name_for(m)
        print(f"{m:<26}{name:<14}{why}")

    # 直接用 encoding_for_model 拿 Encoding 对象；未知模型会抛 KeyError
    enc = tiktoken.encoding_for_model("gpt-4o")
    print("\nencoding_for_model('gpt-4o') ->", enc.name, "n_vocab =", enc.n_vocab)
    try:
        tiktoken.encoding_for_model("my-private-model")
    except KeyError as e:
        print("未知模型抛出 KeyError：", str(e)[:70], "...")

    # 同一句话在两代编码下的 token 数
    text = "你好，tiktoken！"
    for m in ["gpt-4", "gpt-4o"]:
        e = get_encoding_for(m)
        print(f"{m:<8} -> {e.name:<12} {len(e.encode(text))} tokens")


if __name__ == "__main__":
    main()

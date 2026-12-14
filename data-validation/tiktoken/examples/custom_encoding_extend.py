"""基于 cl100k_base 扩展自定义特殊 token（tiktoken README「Extending tiktoken」方式一）。

运行：python examples/custom_encoding_extend.py

注意：这只是在“本地分词器”里多登记了两个特殊 token。OpenAI 官方模型并不会因此
认识 <|im_start|>/<|im_end|> 这两个 id；这个模式适合自研/自部署模型，或离线预处理。
"""

from __future__ import annotations

import tiktoken


def build_chatml_encoding() -> tiktoken.Encoding:
    base = tiktoken.get_encoding("cl100k_base")
    # README 注明：生产中应直接加载参数而非访问私有属性；这里为了短小沿用 README 写法。
    return tiktoken.Encoding(
        name="cl100k_im",  # 改了特殊 token 集合，必须换名字
        pat_str=base._pat_str,
        mergeable_ranks=base._mergeable_ranks,
        special_tokens={
            **base._special_tokens,
            "<|im_start|>": 100264,
            "<|im_end|>": 100265,
        },
    )


def main() -> None:
    base = tiktoken.get_encoding("cl100k_base")
    enc = build_chatml_encoding()

    # n_vocab 取“最大 token id + 1”，新 id(100264/100265) 小于已有的 100276，所以不变
    print("基础编码 n_vocab =", base.n_vocab, "；扩展后 n_vocab =", enc.n_vocab)
    print("新增的特殊 token：", sorted(enc.special_tokens_set - base.special_tokens_set))

    prompt = "<|im_start|>user\n你好<|im_end|>\n<|im_start|>assistant\n"

    # 基础编码里 <|im_start|> 只是普通文字，被拆成多个 token
    base_ids = base.encode_ordinary(prompt)
    print(f"\ncl100k_base：{len(base_ids)} tokens（模板被当普通文本拆开）")

    # 扩展编码：放行后被编码成单个特殊 token
    ids = enc.encode(prompt, allowed_special={"<|im_start|>", "<|im_end|>"})
    print(f"cl100k_im ：{len(ids)} tokens")
    print("   ids =", ids)
    assert ids.count(100264) == 2 and ids.count(100265) == 1
    assert enc.decode(ids) == prompt  # 往返一致

    # 没放行时，同样默认拒绝
    try:
        enc.encode(prompt)
    except ValueError as e:
        print("\n未放行时：", str(e).splitlines()[0])


if __name__ == "__main__":
    main()

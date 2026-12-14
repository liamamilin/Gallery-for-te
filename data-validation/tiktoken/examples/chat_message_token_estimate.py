"""估算 Chat Completions 风格 messages 的 prompt token 数（OpenAI Cookbook 写法改编）。

运行：python examples/chat_message_token_estimate.py

这是“估算”，不是账单：OpenAI Cookbook 明确说明不同模型的消息封装开销可能变化，
且使用 tools/functions 时还会额外消耗 token（本脚本不含）。
"""

from __future__ import annotations

import tiktoken

# Cookbook (How_to_count_tokens_with_tiktoken) 中列出的、每条消息 3 token 开销的模型
_PER_MESSAGE_3 = {
    "gpt-3.5-turbo-0125",
    "gpt-4-0314",
    "gpt-4-32k-0314",
    "gpt-4-0613",
    "gpt-4-32k-0613",
    "gpt-4o-mini-2024-07-18",
    "gpt-4o-2024-08-06",
}


def num_tokens_from_messages(messages: list[dict], model: str = "gpt-4o-2024-08-06") -> int:
    """返回 messages 的估算 prompt token 数（仅覆盖值为字符串的字段）。"""
    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("o200k_base")

    if model in _PER_MESSAGE_3:
        tokens_per_message, tokens_per_name = 3, 1
    elif "gpt-3.5-turbo" in model:
        return num_tokens_from_messages(messages, "gpt-3.5-turbo-0125")
    elif "gpt-4o-mini" in model:
        return num_tokens_from_messages(messages, "gpt-4o-mini-2024-07-18")
    elif "gpt-4o" in model:
        return num_tokens_from_messages(messages, "gpt-4o-2024-08-06")
    elif "gpt-4" in model:
        return num_tokens_from_messages(messages, "gpt-4-0613")
    else:
        raise NotImplementedError(f"没有为模型 {model!r} 登记消息开销规则")

    total = 0
    for msg in messages:
        total += tokens_per_message
        for key, value in msg.items():
            # encode_ordinary：用户内容里出现特殊 token 字样时也不会抛错
            total += len(enc.encode_ordinary(value))
            if key == "name":
                total += tokens_per_name
    total += 3  # 每次回复都以 <|start|>assistant<|message|> 引导
    return total


def main() -> None:
    messages = [
        {"role": "system", "content": "你是一个简洁的中文助手。"},
        {"role": "user", "content": "用一句话解释什么是 BPE 分词。", "name": "alice"},
        {"role": "assistant", "content": "BPE 会反复合并最常见的相邻字节对，得到子词词表。"},
        {"role": "user", "content": "那 tiktoken 是什么？"},
    ]

    for model in ["gpt-4o-2024-08-06", "gpt-4o-mini-2024-07-18", "gpt-4-0613", "gpt-3.5-turbo-0125"]:
        print(f"{model:<26} 估算 prompt tokens = {num_tokens_from_messages(messages, model)}")

    # 拆开看：每条消息各占多少（含 3 token 封装；name 额外 +1）
    model = "gpt-4o-2024-08-06"
    print(f"\n逐条拆解（{model}）：")
    running = 0
    for i, m in enumerate(messages):
        n = num_tokens_from_messages([m], model) - 3  # 去掉单条调用里重复计的回复引导
        running += n
        print(f"  #{i} {m['role']:<10} {n:>3} tokens")
    print(f"  合计 {running} + 回复引导 3 = {running + 3}")
    assert running + 3 == num_tokens_from_messages(messages, model)

    # 估算剩余可用于回复的 token：context_window 为示例值，请按所用模型官方文档填写
    context_window = 8192
    reserve_for_reply = 1024
    used = num_tokens_from_messages(messages, model)
    print(f"\n假设窗口 {context_window}、为回复预留 {reserve_for_reply}：还可再塞 {context_window - reserve_for_reply - used} tokens")

    try:
        num_tokens_from_messages(messages, "claude-sonnet-4")
    except NotImplementedError as e:
        print("\n未知模型：", e)


if __name__ == "__main__":
    main()

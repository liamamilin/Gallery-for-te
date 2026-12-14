"""按 token 预算裁剪对话历史：保留 system 与最近的轮次，丢弃最旧的。

运行：python examples/chat_trim_history.py

估算规则同 chat_message_token_estimate（每条消息 3 token + 回复引导 3 token），
属于估算，不保证与服务端计费完全一致。
"""

from __future__ import annotations

import tiktoken

TOKENS_PER_MESSAGE = 3
REPLY_PRIMING = 3


def message_cost(enc: tiktoken.Encoding, msg: dict) -> int:
    cost = TOKENS_PER_MESSAGE
    for key, value in msg.items():
        cost += len(enc.encode_ordinary(value))
        if key == "name":
            cost += 1
    return cost


def trim_history(enc: tiktoken.Encoding, messages: list[dict], budget: int) -> list[dict]:
    """保留所有 system 消息 + 尽可能多的最新消息，总估算 token ≤ budget。

    从最新往最旧累加，遇到第一条放不下的就停止（不跳着保留更旧的消息，避免上下文断裂）。
    """
    system = [m for m in messages if m["role"] == "system"]
    rest = [m for m in messages if m["role"] != "system"]

    used = REPLY_PRIMING + sum(message_cost(enc, m) for m in system)
    if used > budget:
        raise ValueError(f"system 消息本身（{used} tokens）已超过预算 {budget}")

    kept_rev: list[dict] = []
    for m in reversed(rest):
        c = message_cost(enc, m)
        if used + c > budget:
            break
        kept_rev.append(m)
        used += c
    return system + list(reversed(kept_rev))


def total_cost(enc: tiktoken.Encoding, messages: list[dict]) -> int:
    return REPLY_PRIMING + sum(message_cost(enc, m) for m in messages)


def main() -> None:
    enc = tiktoken.get_encoding("o200k_base")

    messages = [{"role": "system", "content": "你是一个耐心的中文助教。"}]
    for i in range(1, 9):
        messages.append({"role": "user", "content": f"第 {i} 个问题：请用两句话解释一下第 {i} 个概念。"})
        messages.append({"role": "assistant", "content": f"第 {i} 个回答：这是对第 {i} 个概念的简短解释，包含两句话。"})
    messages.append({"role": "user", "content": "最后一个问题：请总结以上内容。"})

    full = total_cost(enc, messages)
    print(f"完整历史：{len(messages)} 条消息，估算 {full} tokens")

    for budget in [200, 120, 60]:
        kept = trim_history(enc, messages, budget)
        cost = total_cost(enc, kept)
        print(f"\n预算 {budget}：保留 {len(kept)} 条，估算 {cost} tokens")
        assert cost <= budget
        assert kept[0]["role"] == "system" and kept[-1] == messages[-1]
        print("  最旧保留的非 system 消息：", kept[1]["content"] if len(kept) > 1 else "（无）")

    try:
        trim_history(enc, messages, 10)
    except ValueError as e:
        print("\n预算过小：", e)


if __name__ == "__main__":
    main()

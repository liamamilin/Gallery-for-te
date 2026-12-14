"""批量统计多篇文档的 token：encode_ordinary_batch 多线程，并汇总预算占用。

运行：python examples/batch_count_documents.py
"""

from __future__ import annotations

import time

import tiktoken

SEED_DOCS = [
    "Tiktoken 是 OpenAI 开源的快速 BPE 分词库。",
    "Batch encoding runs several strings in parallel threads.",
    "def handler(event):\n    return {'ok': True, 'n': len(event)}\n",
    "客服工单：用户反馈订单 20260101 未发货，请尽快处理。",
    "",
]


def make_docs(n: int) -> list[str]:
    """用固定种子文本合成 n 篇长度不同的文档（可复现，不依赖外部文件）。"""
    docs = []
    for i in range(n):
        base = SEED_DOCS[i % len(SEED_DOCS)]
        docs.append((base + " ") * (1 + i % 7))
    return docs


def main() -> None:
    enc = tiktoken.get_encoding("o200k_base")
    docs = make_docs(2000)

    t0 = time.perf_counter()
    sequential = [enc.encode_ordinary(d) for d in docs]
    t_seq = time.perf_counter() - t0

    t0 = time.perf_counter()
    batched = enc.encode_ordinary_batch(docs, num_threads=8)
    t_batch = time.perf_counter() - t0

    # 结果必须与逐条编码完全一致
    assert batched == sequential

    counts = [len(t) for t in batched]
    total = sum(counts)
    print(f"文档数 = {len(docs)}，token 总数 = {total}，平均 = {total / len(docs):.1f}，最大 = {max(counts)}")
    print("前 5 篇 token 数：", counts[:5])
    print(f"耗时（仅供参考，随机器而变）：逐条 {t_seq * 1000:.1f} ms，批量 {t_batch * 1000:.1f} ms")

    # 预算检查：哪些文档超过单篇上限
    limit = 100
    over = [i for i, c in enumerate(counts) if c > limit]
    print(f"\n单篇上限 {limit} tokens：{len(over)} 篇超限，例如下标 {over[:5]}")

    # 用累计 token 做简单装箱：每批不超过 BATCH_BUDGET
    BATCH_BUDGET = 2000
    batches, cur, cur_n = [], [], 0
    for i, c in enumerate(counts):
        if cur and cur_n + c > BATCH_BUDGET:
            batches.append(cur)
            cur, cur_n = [], 0
        cur.append(i)
        cur_n += c
    if cur:
        batches.append(cur)
    print(f"按每批 ≤ {BATCH_BUDGET} tokens 装箱 -> {len(batches)} 批")
    for b in batches:
        assert sum(counts[i] for i in b) <= BATCH_BUDGET or len(b) == 1

    # encode_batch 与 encode 一样默认拒绝特殊 token 字样
    try:
        enc.encode_batch(["正常文本", "含 <|endoftext|> 的文本"])
    except ValueError:
        print("\nencode_batch 默认拒绝特殊 token 字样；批量统计用户文本请用 encode_ordinary_batch")


if __name__ == "__main__":
    main()

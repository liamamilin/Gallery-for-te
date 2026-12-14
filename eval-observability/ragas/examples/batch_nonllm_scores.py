#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
from ragas.metrics.collections import NonLLMStringSimilarity

SAMPLES = [
    ("巴黎是法国首都", "巴黎是法国的首都"),
    ("完全不同的句子", "xyz"),
]

def main():
    scorer = NonLLMStringSimilarity()
    scores = []
    for ref, resp in SAMPLES:
        scores.append(float(scorer.score(reference=ref, response=resp).value))
    print("scores=", scores)
    assert scores[0] > scores[1]
    print("OK: 批量非 LLM 评分")

if __name__ == "__main__":
    main()

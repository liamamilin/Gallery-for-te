#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
from ragas.metrics.collections import StringPresence

def main():
    scorer = StringPresence()
    # reference 是否出现在 response 中（依实现：检查 reference substring in response）
    hit = float(scorer.score(response="答案是巴黎，位于法国。", reference="巴黎").value)
    miss = float(scorer.score(response="答案是伦敦。", reference="巴黎").value)
    print("hit=", hit, "miss=", miss)
    assert hit == 1.0 and miss == 0.0
    print("OK: StringPresence")

if __name__ == "__main__":
    main()

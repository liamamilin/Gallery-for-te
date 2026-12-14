#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
"""非 LLM 字符串相似度（collections API，可 sync score）。"""
from ragas.metrics.collections import NonLLMStringSimilarity, DistanceMeasure

def main():
    scorer = NonLLMStringSimilarity(distance_measure=DistanceMeasure.LEVENSHTEIN)
    result = scorer.score(
        reference="The Eiffel Tower is located in Paris.",
        response="The Eiffel Tower is located in India.",
    )
    val = float(result.value)
    print("similarity=", val)
    assert 0.0 <= val <= 1.0
    assert val > 0.7
    print("OK: NonLLMStringSimilarity")

if __name__ == "__main__":
    main()

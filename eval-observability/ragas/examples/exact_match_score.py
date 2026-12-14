#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
from ragas.metrics.collections import ExactMatch

def main():
    scorer = ExactMatch()
    ok = float(scorer.score(response="北京", reference="北京").value)
    bad = float(scorer.score(response="上海", reference="北京").value)
    print("exact_ok=", ok, "exact_bad=", bad)
    assert ok == 1.0 and bad == 0.0
    print("OK: ExactMatch")

if __name__ == "__main__":
    main()

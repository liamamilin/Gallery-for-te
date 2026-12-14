#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
from ragas import EvaluationDataset
from ragas.dataset_schema import SingleTurnSample

def main():
    rows = [
        SingleTurnSample(user_input="1+1?", response="2", reference="2"),
        SingleTurnSample(user_input="首都?", response="北京", reference="北京"),
    ]
    ds = EvaluationDataset(samples=rows)
    print("len=", len(ds))
    assert len(ds) == 2
    print("OK: EvaluationDataset")

if __name__ == "__main__":
    main()

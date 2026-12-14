#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
from ragas.dataset_schema import SingleTurnSample

def main():
    s = SingleTurnSample(
        user_input="埃菲尔铁塔在哪？",
        response="在巴黎。",
        reference="埃菲尔铁塔位于巴黎。",
        retrieved_contexts=["埃菲尔铁塔是巴黎地标。"],
    )
    print("user_input=", s.user_input)
    print("response=", s.response)
    assert s.reference
    print("OK: SingleTurnSample")

if __name__ == "__main__":
    main()

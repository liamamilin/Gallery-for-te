#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import default_model, completion_kwargs, ollama_up

def main():
    print("ollama_up=", ollama_up())
    print("model=", default_model())
    print("kwargs=", {k: v for k, v in completion_kwargs().items() if k != "extra_body"})
    assert default_model()
    print("OK: 已解析默认 LiteLLM 后端")

if __name__ == "__main__":
    main()

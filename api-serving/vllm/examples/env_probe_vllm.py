#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import vllm_importable, model_id

def main():
    ok, info = vllm_importable()
    print("importable=", ok)
    print("info=", info)
    print("default_model=", model_id())
    print("OK: 环境探测完成（不假装 GPU 成功）")

if __name__ == "__main__":
    main()

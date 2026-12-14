#!/usr/bin/env python3
"""vLLM Gallery：探测是否可导入；不可用则诚实退出。"""
from __future__ import annotations
import os
import shutil
import sys


def vllm_importable() -> tuple[bool, str]:
    try:
        import vllm
        return True, getattr(vllm, "__version__", "?")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def require_vllm():
    ok, info = vllm_importable()
    if not ok:
        print("UNVERIFIED/EXTERNAL: 本机无法 import vllm")
        print("原因:", info)
        print("环境要求:")
        print("  - Linux + NVIDIA GPU（或文档支持的后端）+ 匹配的 CUDA")
        print("  - pip install vllm  （或按官方 wheel 安装）")
        print("  - 足够显存的 HF 模型，如 Qwen/Qwen2.5-0.5B-Instruct")
        print("  - 可选: export VLLM_MODEL=...")
        print("OK: 已诚实标记未在本机 GPU 验证（示例代码仍完整可复制）")
        sys.exit(0)
    return info


def model_id() -> str:
    return os.getenv("VLLM_MODEL", "Qwen/Qwen2.5-0.5B-Instruct")

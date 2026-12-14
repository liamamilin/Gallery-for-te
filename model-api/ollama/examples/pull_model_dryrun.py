#!/usr/bin/env python3
"""拉取模型：若目标已存在则跳过实际 pull；否则 pull 轻量名（默认已存在的聊天模型做 show）。"""
from __future__ import annotations
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_ollama, list_model_names, pick_chat_model
import ollama

def main() -> None:
    require_ollama()
    target = os.getenv("OLLAMA_PULL_MODEL", pick_chat_model())
    names = list_model_names()
    if any(n == target or n.startswith(target) for n in names):
        info = ollama.show(target)
        modelfile = getattr(info, "modelfile", None) or (info.get("modelfile") if isinstance(info, dict) else "")
        print(f"already_present={target}")
        print(f"modelfile_chars={len(modelfile or '')}")
        print("OK: 模型已在本地，用 show 代替重复 pull（避免长时间下载）")
        return
    print(f"pulling {target} ...")
    stream = ollama.pull(target, stream=True)
    last = None
    for ev in stream:
        last = ev
        status = getattr(ev, "status", None) or (ev.get("status") if isinstance(ev, dict) else ev)
        print(status)
    print("last=", last)
    print("OK: pull 完成")

if __name__ == "__main__":
    main()

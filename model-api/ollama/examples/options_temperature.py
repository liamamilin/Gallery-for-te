#!/usr/bin/env python3
"""对比 temperature=0 与 temperature=1.2 的输出差异（同提示）。"""
from __future__ import annotations
import json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_ollama, pick_chat_model, HOST

def once(model: str, temp: float) -> str:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "发明一个两个汉字的虚构地名，只输出这两个字。"}],
        "stream": False,
        "think": False,
        "options": {"temperature": temp, "num_predict": 16, "seed": 1 if temp == 0 else None},
    }
    # 去掉 None seed
    if payload["options"]["seed"] is None:
        del payload["options"]["seed"]
    req = urllib.request.Request(
        f"{HOST}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    return (data.get("message") or {}).get("content") or ""

def main() -> None:
    require_ollama()
    model = pick_chat_model()
    a = once(model, 0.0).strip()
    b = once(model, 1.2).strip()
    print(f"model={model}")
    print("temp0:", a)
    print("temp1.2:", b)
    assert a and b
    print("OK: 两次调用均返回文本（temperature 选项已生效传递）")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Vision：把本地 PNG 编成 data URL，请多模态模型用一句话描述。"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, message_text, resolve_mode
import os

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "red_square.png"

def ensure_fixture() -> Path:
    if FIXTURE.exists():
        return FIXTURE
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    # 最小 8x8 红块 PNG
    import struct, zlib
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    w = h = 8
    raw = b"".join(b"\x00" + b"\xff\x00\x00" * w for _ in range(h))
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    FIXTURE.write_bytes(png)
    return FIXTURE

def main() -> None:
    path = ensure_fixture()
    b64 = base64.b64encode(path.read_bytes()).decode()
    data_url = f"data:image/png;base64,{b64}"
    client, mode = make_client()
    model = os.getenv("OPENAI_VISION_MODEL") or os.getenv("OPENAI_MODEL")
    if not model:
        model = "gpt-4o-mini" if mode == "external" else "qwen3-vl:8b-instruct-q4_K_M"
    print(f"[mode={mode}] model={model} image={path.name}")
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "用中文一句话描述这张图的主色，不超过 20 字。"},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                }
            ],
            max_tokens=128,
        )
        text = message_text(resp.choices[0].message).strip()
        print("reply:", text[:400])
        assert text
        print("OK: vision chat 返回描述")
    except Exception as e:
        print(f"VISION_ERROR: {type(e).__name__}: {e}")
        if mode == "mock":
            raise
        print("PARTIAL: 当前网关/模型未完成视觉调用（保留案例代码与 fixture）")

if __name__ == "__main__":
    main()

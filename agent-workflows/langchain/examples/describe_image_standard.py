"""用标准 image content block + 本机视觉模型描述本地样例图。"""

from __future__ import annotations

import base64
import os
from pathlib import Path

from langchain_core.messages import HumanMessage
from langchain_core.messages.content import create_image_block
from langchain_openai import ChatOpenAI

from _gallery_runtime import apply_ollama_env

IMAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "describe-image-standard"
    / "sample-product.png"
)

# 视觉模型优先；可用 OPENAI_VISION_MODEL 覆盖
DEFAULT_VISION = "qwen3-vl:8b-instruct-q4_K_M"


def main() -> None:
    cfg = apply_ollama_env()
    vision_model = os.environ.get("OPENAI_VISION_MODEL", DEFAULT_VISION)
    raw = IMAGE_PATH.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")

    # v1 标准块：type=image + base64 + mime_type（运行时再译成 provider 格式）
    image_block = create_image_block(base64=b64, mime_type="image/png")
    message = HumanMessage(
        content_blocks=[
            {"type": "text", "text": "用中文一句话描述这张图片的可见内容。"},
            image_block,
        ]
    )

    model = ChatOpenAI(
        model=vision_model,
        temperature=0,
        base_url=cfg["OPENAI_API_BASE"],
        api_key=cfg["OPENAI_API_KEY"],
    )
    reply = model.invoke([message])
    text = reply.content if isinstance(reply.content, str) else str(reply.content)
    print({"vision_model": vision_model, "description": text})


if __name__ == "__main__":
    main()

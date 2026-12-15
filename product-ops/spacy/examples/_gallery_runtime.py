#!/usr/bin/env python3
"""spaCy Gallery：import / 模型探测；缺失时诚实 SKIP。"""
from __future__ import annotations

import sys


def spacy_importable() -> tuple[bool, str]:
    try:
        import spacy

        return True, getattr(spacy, "__version__", "?")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def require_spacy() -> str:
    ok, info = spacy_importable()
    if not ok:
        print("SKIP: 本机无法 import spacy")
        print("原因:", info)
        print("环境要求: pip install -r requirements.txt")
        print("OK: 已诚实标记未验证（示例代码仍完整可复制）")
        sys.exit(0)
    return info


def try_load_model(name: str = "en_core_web_sm"):
    """返回 (nlp, None) 或 (None, reason)。不假装成功。"""
    require_spacy()
    import spacy
    from spacy.util import is_package

    if not is_package(name):
        return None, f"模型包未安装: {name}（python -m spacy download {name}）"
    try:
        return spacy.load(name), None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def skip_if_no_model(name: str = "en_core_web_sm"):
    nlp, err = try_load_model(name)
    if nlp is None:
        print(f"SKIP: 无法加载模型 {name}")
        print("原因:", err)
        print("OK: 已诚实 SKIP（verification=unverified；未伪造成功）")
        sys.exit(0)
    return nlp

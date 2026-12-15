"""本机 pyenv Python 常缺 _lzma；为 librosa→pooch 导入打补丁（不提供真实压缩）。"""
from __future__ import annotations

import sys
import types


def ensure_lzma_shim() -> None:
    try:
        import _lzma  # noqa: F401

        return
    except Exception:
        pass

    class LZMAError(Exception):
        pass

    class LZMACompressor:
        def __init__(self, *a, **k):
            raise LZMAError("lzma unavailable")

        def compress(self, data):
            raise LZMAError("lzma unavailable")

        def flush(self):
            return b""

    class LZMADecompressor:
        def __init__(self, *a, **k):
            raise LZMAError("lzma unavailable")

        def decompress(self, data):
            raise LZMAError("lzma unavailable")

    mod = types.ModuleType("_lzma")
    mod.LZMAError = LZMAError
    mod.LZMACompressor = LZMACompressor
    mod.LZMADecompressor = LZMADecompressor
    mod.FORMAT_AUTO = 0
    mod.FORMAT_XZ = 1
    mod.FORMAT_ALONE = 2
    mod.FORMAT_RAW = 3
    mod.CHECK_NONE = 0
    mod.CHECK_CRC32 = 1
    mod.CHECK_CRC64 = 4
    mod.CHECK_SHA256 = 10
    mod._encode_filter_properties = lambda *a, **k: b""
    mod._decode_filter_properties = lambda *a, **k: {}
    sys.modules["_lzma"] = mod
    for name in ("lzma", "pooch"):
        if name in sys.modules:
            del sys.modules[name]
    for key in list(sys.modules):
        if key.startswith("pooch."):
            del sys.modules[key]


ensure_lzma_shim()

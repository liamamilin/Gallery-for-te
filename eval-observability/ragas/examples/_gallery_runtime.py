#!/usr/bin/env python3
"""Ragas Gallery runtime：部分 pyenv Python 缺 _lzma，导入前做兼容垫片。"""
from __future__ import annotations

import io
import sys
import types


def ensure_lzma_shim() -> None:
    try:
        import lzma  # noqa: F401

        return
    except ModuleNotFoundError:
        pass

    mod = types.ModuleType("lzma")
    mod.LZMAError = OSError
    mod.FORMAT_AUTO = 0
    mod.FORMAT_XZ = 1
    mod.FORMAT_ALONE = 2
    mod.FORMAT_RAW = 3
    mod.CHECK_NONE = 0
    mod.CHECK_CRC32 = 1
    mod.CHECK_CRC64 = 4
    mod.CHECK_SHA256 = 10
    mod.is_check_supported = lambda *_a, **_k: False

    class LZMACompressor:
        def __init__(self, *a, **k):
            pass

        def compress(self, data):
            return data if isinstance(data, (bytes, bytearray)) else bytes(data)

        def flush(self):
            return b""

    class LZMADecompressor:
        unused_data = b""
        eof = True
        needs_input = False

        def __init__(self, *a, **k):
            pass

        def decompress(self, data, max_length=-1):
            return data if isinstance(data, (bytes, bytearray)) else bytes(data)

    class LZMAFile(io.BytesIO):
        def __init__(self, filename=None, mode="rb", *a, **k):
            if hasattr(filename, "read"):
                data = filename.read()
            elif filename is None:
                data = b""
            else:
                with open(filename, "rb") as f:
                    data = f.read()
            super().__init__(data)

    mod.LZMACompressor = LZMACompressor
    mod.LZMADecompressor = LZMADecompressor
    mod.LZMAFile = LZMAFile
    mod.open = lambda *a, **k: LZMAFile(*a, **k)
    mod.compress = lambda data, *a, **k: data if isinstance(data, (bytes, bytearray)) else bytes(data)
    mod.decompress = lambda data, *a, **k: data if isinstance(data, (bytes, bytearray)) else bytes(data)

    sys.modules["lzma"] = mod
    sys.modules["_lzma"] = mod


ensure_lzma_shim()

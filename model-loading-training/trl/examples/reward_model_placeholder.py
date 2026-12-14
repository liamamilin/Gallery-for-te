"""奖励分占位。"""

def _ensure_lzma_shim() -> None:
    """Some pyenv builds lack _lzma; provide a file-like shim so datasets/trl can import."""
    import io
    import sys
    import types

    try:
        import lzma as _real  # noqa: F401
        if hasattr(_real, "LZMAFile"):
            return
    except Exception:
        pass

    fake = types.ModuleType("lzma")

    class LZMAError(Exception):
        pass

    class LZMAFile(io.BufferedIOBase):
        def __init__(self, filename=None, mode="rb", **kwargs):
            self._buf = io.BytesIO()
            self._closed = False

        def readable(self):
            return True

        def writable(self):
            return True

        def seekable(self):
            return True

        def read(self, size=-1):
            return self._buf.read(size)

        def write(self, b):
            return self._buf.write(b)

        def seek(self, pos, whence=0):
            return self._buf.seek(pos, whence)

        def tell(self):
            return self._buf.tell()

        def close(self):
            self._closed = True

        @property
        def closed(self):
            return self._closed

    class _Comp(io.BufferedIOBase):
        def __init__(self, *args, **kwargs):
            pass

        def compress(self, data):
            return b""

        def decompress(self, data):
            return b""

        def flush(self):
            return b""

    fake.LZMAError = LZMAError
    fake.LZMAFile = LZMAFile
    fake.LZMACompressor = _Comp
    fake.LZMADecompressor = _Comp
    fake.FORMAT_AUTO = 0
    fake.FORMAT_XZ = 1
    fake.FORMAT_ALONE = 2
    fake.FORMAT_RAW = 3
    fake.CHECK_NONE = 0
    fake.CHECK_CRC32 = 1
    fake.CHECK_CRC64 = 4
    fake.CHECK_SHA256 = 10
    fake.CHECK_ID_MAX = 15
    fake.CHECK_UNKNOWN = 16
    fake.is_check_supported = lambda _x: False
    fake.open = lambda *a, **k: LZMAFile(*a, **k)
    fake.compress = lambda *a, **k: b""
    fake.decompress = lambda *a, **k: b""
    sys.modules["lzma"] = fake


_ensure_lzma_shim()


import torch
from transformers import BertConfig, BertForSequenceClassification

def main() -> None:
    cfg = BertConfig(vocab_size=40, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16, num_labels=1)
    model = BertForSequenceClassification(cfg)
    ids = torch.randint(0, 40, (2, 5))
    scores = model(input_ids=ids).logits
    print(f"scores shape={list(scores.shape)}")
    assert scores.shape == torch.Size([2, 1])
    print("PASS")

if __name__ == "__main__":
    main()

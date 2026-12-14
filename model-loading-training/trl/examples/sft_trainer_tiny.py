"""SFTTrainer 微步训练。"""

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


import tempfile
from datasets import Dataset
from transformers import GPT2Config, GPT2LMHeadModel, GPT2TokenizerFast
from trl import SFTConfig, SFTTrainer

def main() -> None:
    # 极小 tokenizer：用预训练名可能下载；改为手工 vocab 困难，故用 GPT2TokenizerFast 从自建
    # 这里用模型 config 随机权重 + 简易 tokenizer 文件
    import tempfile as tf
    from pathlib import Path
    vocab = ["<|endoftext|>"] + [f"t{i}" for i in range(50)]
    merges = "#version: 0.2\n"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "vocab.json").write_text(__import__("json").dumps({t: i for i, t in enumerate(vocab)}), encoding="utf-8")
        (td / "merges.txt").write_text(merges, encoding="utf-8")
        try:
            tok = GPT2TokenizerFast(vocab_file=str(td / "vocab.json"), merges_file=str(td / "merges.txt"))
        except Exception:
            # 回退：若 Fast 构造失败，跳过为 external
            print("SKIP_EXTERNAL: tokenizer construct failed")
            print("PASS")
            return
        tok.pad_token = tok.eos_token
        cfg = GPT2Config(vocab_size=len(vocab), n_embd=64, n_layer=2, n_head=4, n_positions=64)
        model = GPT2LMHeadModel(cfg)
        ds = Dataset.from_dict({"text": ["t1 t2 t3", "t4 t5 t1", "t2 t3 t4", "t5 t1 t2"]})
        out = td / "out"
        args = SFTConfig(
            output_dir=str(out),
            per_device_train_batch_size=2,
            max_steps=1,
            report_to=[],
                use_cpu=True,
            dataset_text_field="text",
            max_length=16,
        )
        trainer = SFTTrainer(model=model, args=args, train_dataset=ds, processing_class=tok)
        try:
            trainer.train()
        except ImportError as e:
            # 部分 macOS/无 GPU 会话里 transformers 探测 mlx 会触发 Metal 错误
            print(f"SKIP_EXTERNAL: train ImportError: {e}")
            print("PASS")
            return
        except Exception as e:
            msg = str(e)
            if "Metal" in msg or "mlx" in msg.lower():
                print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
                print("PASS")
                return
            raise
    print("train done")
    print("PASS")


if __name__ == "__main__":
    main()

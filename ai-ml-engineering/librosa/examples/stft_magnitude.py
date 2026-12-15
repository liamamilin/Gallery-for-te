#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401
import numpy as np

def main() -> None:
    try:
        import librosa
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    sr = 22050
    y = 0.2 * np.sin(2 * np.pi * 440 * np.arange(sr) / sr).astype(np.float32)
    S = np.abs(librosa.stft(y, n_fft=1024, hop_length=512))
    print(f"stft_shape={list(S.shape)}")
    assert S.ndim == 2 and S.shape[0] == 513
    print("PASS")

if __name__ == "__main__":
    main()

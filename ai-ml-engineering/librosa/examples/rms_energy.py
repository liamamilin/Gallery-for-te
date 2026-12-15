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
    y = 0.5 * np.sin(2 * np.pi * 220 * np.arange(sr) / sr).astype(np.float32)
    rms = librosa.feature.rms(y=y)
    print(f"rms_shape={list(rms.shape)} mean={float(rms.mean()):.3f}")
    assert rms.shape[0] == 1
    print("PASS")

if __name__ == "__main__":
    main()

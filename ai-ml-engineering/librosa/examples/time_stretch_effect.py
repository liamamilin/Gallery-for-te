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
    y2 = librosa.effects.time_stretch(y, rate=1.5)
    print(f"in={y.shape[0]} out={y2.shape[0]}")
    assert y2.shape[0] < y.shape[0]
    print("PASS")

if __name__ == "__main__":
    main()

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
    orig_sr, target_sr = 22050, 16000
    y = 0.2 * np.sin(2 * np.pi * 440 * np.arange(orig_sr) / orig_sr).astype(np.float32)
    y2 = librosa.resample(y, orig_sr=orig_sr, target_sr=target_sr)
    times = librosa.frames_to_time([0, 10], sr=orig_sr, hop_length=512)
    print(f"resample_out={y2.shape[0]} times={times.tolist()}")
    assert abs(y2.shape[0] - int(round(len(y) * target_sr / orig_sr))) <= 2
    print("PASS")

if __name__ == "__main__":
    main()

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
    y = np.zeros(sr * 4, dtype=np.float32)
    period = int(sr * 0.5)
    for i in range(0, len(y), period):
        y[i : i + 200] = 1.0
    try:
        tempo = float(librosa.feature.tempo(y=y, sr=sr)[0])
    except Exception:
        tempo = float(librosa.beat.tempo(y=y, sr=sr)[0])
    print(f"tempo_bpm={tempo:.1f}")
    assert 60.0 < tempo < 200.0
    print("PASS")

if __name__ == "__main__":
    main()

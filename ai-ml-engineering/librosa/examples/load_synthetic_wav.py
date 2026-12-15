#!/usr/bin/env python3
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401
import numpy as np

def main() -> None:
    try:
        import librosa
        import soundfile as sf
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    sr = 22050
    t = np.linspace(0, 0.5, int(sr * 0.5), endpoint=False)
    y0 = 0.2 * np.sin(2 * np.pi * 440 * t).astype(np.float32)
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "tone.wav"
        sf.write(path, y0, sr)
        y, loaded_sr = librosa.load(path, sr=None)
    print(f"sr={loaded_sr} samples={y.shape[0]}")
    assert loaded_sr == sr and y.size > 0
    print("PASS")

if __name__ == "__main__":
    main()

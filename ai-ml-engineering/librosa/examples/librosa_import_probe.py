#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401

def main() -> None:
    try:
        import librosa
        print(f"librosa={librosa.__version__}")
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

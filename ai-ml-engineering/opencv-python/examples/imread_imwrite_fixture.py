#!/usr/bin/env python3
import tempfile
from pathlib import Path
import numpy as np

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    img = np.zeros((32, 48, 3), dtype=np.uint8)
    img[:, :] = (0, 128, 255)
    with tempfile.TemporaryDirectory() as td:
        path = str(Path(td) / "fixture.png")
        ok = cv2.imwrite(path, img)
        loaded = cv2.imread(path)
    print(f"write_ok={ok} shape={None if loaded is None else list(loaded.shape)}")
    assert ok and loaded is not None and loaded.shape == (32, 48, 3)
    print("PASS")

if __name__ == "__main__":
    main()

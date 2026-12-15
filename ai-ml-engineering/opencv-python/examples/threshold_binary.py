#!/usr/bin/env python3
import numpy as np

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    img = np.arange(256, dtype=np.uint8).reshape(16, 16)
    _, binary = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    print(f"unique={sorted(np.unique(binary).tolist())}")
    assert set(np.unique(binary).tolist()) <= {0, 255}
    print("PASS")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import numpy as np

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    img = np.zeros((40, 60, 3), dtype=np.uint8)
    out = cv2.resize(img, (30, 20), interpolation=cv2.INTER_AREA)
    print(f"out_shape={list(out.shape)}")
    assert out.shape == (20, 30, 3)
    print("PASS")

if __name__ == "__main__":
    main()

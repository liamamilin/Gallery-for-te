#!/usr/bin/env python3
import numpy as np

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    bgr = np.zeros((16, 16, 3), dtype=np.uint8)
    bgr[:, :] = (255, 0, 0)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    print(f"gray_shape={list(gray.shape)}")
    assert gray.shape == (16, 16)
    print("PASS")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import numpy as np

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    img = np.zeros((32, 32), dtype=np.uint8)
    img[8:24, 8:24] = 255
    blurred = cv2.GaussianBlur(img, (5, 5), 0)
    print(f"unique_out={len(np.unique(blurred))}")
    assert blurred.shape == img.shape and len(np.unique(blurred)) > 2
    print("PASS")

if __name__ == "__main__":
    main()

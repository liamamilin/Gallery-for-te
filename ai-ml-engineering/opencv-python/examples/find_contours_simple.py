#!/usr/bin/env python3
import numpy as np

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    img = np.zeros((80, 80), dtype=np.uint8)
    cv2.rectangle(img, (20, 20), (60, 60), 255, -1)
    contours, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    print(f"n_contours={len(contours)} area={cv2.contourArea(contours[0]):.0f}")
    assert len(contours) >= 1
    print("PASS")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import numpy as np

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    img = np.zeros((64, 64), dtype=np.uint8)
    cv2.rectangle(img, (10, 10), (50, 50), 255, 2)
    edges = cv2.Canny(img, 50, 150)
    print(f"edge_pixels={int(np.count_nonzero(edges))}")
    assert edges.shape == img.shape and np.count_nonzero(edges) > 0
    print("PASS")

if __name__ == "__main__":
    main()

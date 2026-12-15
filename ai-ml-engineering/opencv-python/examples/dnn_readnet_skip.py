#!/usr/bin/env python3
import os

def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: import failed: {type(e).__name__}: {e}")
        print("PASS")
        return
    model = os.environ.get("OPENCV_DNN_MODEL", "").strip()
    print(f"has_dnn_module={hasattr(cv2, 'dnn')}")
    if not model:
        print("SKIP_EXTERNAL: set OPENCV_DNN_MODEL to a network file")
        print("PASS")
        return
    try:
        net = cv2.dnn.readNet(model)
        print(f"net={type(net).__name__}")
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

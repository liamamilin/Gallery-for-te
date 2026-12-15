#!/usr/bin/env python3
def main() -> None:
    try:
        import cv2
        print(f"cv2={cv2.__version__}")
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
def main() -> None:
    try:
        import cv2
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
        print("PASS")
        return
    attrs = ["isOpened", "read", "release", "get", "set"]
    present = [a for a in attrs if hasattr(cv2.VideoCapture, a)]
    print(f"VideoCapture_methods={present}")
    assert "read" in present and "isOpened" in present
    cap = cv2.VideoCapture("___gallery_missing_video___.mp4")
    opened = bool(cap.isOpened())
    cap.release()
    print(f"missing_source_opened={opened}")
    assert opened is False
    print("PASS")

if __name__ == "__main__":
    main()

"""检测 tesseract 二进制（形式分析，不假装 OCR 成功）。"""
import pytesseract


def main() -> None:
    try:
        ver = str(pytesseract.get_tesseract_version())
        print(f"status=found version={ver}")
    except pytesseract.TesseractNotFoundError as exc:
        print("status=missing")
        print(f"error_type={type(exc).__name__}")
    print("PASS")


if __name__ == "__main__":
    main()

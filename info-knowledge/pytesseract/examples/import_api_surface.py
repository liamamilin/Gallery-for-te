"""导入并枚举 pytesseract OCR 入口（形式分析）。"""
import pytesseract

NEEDED = [
    "image_to_string",
    "image_to_data",
    "image_to_boxes",
    "image_to_osd",
    "image_to_pdf_or_hocr",
    "get_languages",
]


def main() -> None:
    apis = [n for n in NEEDED if callable(getattr(pytesseract, n, None))]
    print(f"apis={apis}")
    assert apis == NEEDED
    try:
        pytesseract.get_tesseract_version()
        has_binary = True
    except pytesseract.TesseractNotFoundError:
        has_binary = False
    print(f"has_binary={has_binary}")
    print("PASS")


if __name__ == "__main__":
    main()

"""覆盖 tesseract_cmd（形式分析，不调用 OCR）。"""
import pytesseract


def main() -> None:
    mod = pytesseract.pytesseract
    original = mod.tesseract_cmd
    mod.tesseract_cmd = "/tmp/fake-tesseract-for-api-test"
    overridden = mod.tesseract_cmd.endswith("fake-tesseract-for-api-test")
    mod.tesseract_cmd = original
    restored = mod.tesseract_cmd == original
    print(f"overridden={overridden}")
    print(f"restored={restored}")
    assert overridden and restored
    print("PASS")


if __name__ == "__main__":
    main()

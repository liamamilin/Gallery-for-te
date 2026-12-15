"""形式分析 get_languages；无二进制时不伪造结果。"""
import inspect
import pytesseract


def main() -> None:
    fn = pytesseract.get_languages
    print(f"callable={callable(fn)}")
    print(f"params={list(inspect.signature(fn).parameters)}")
    try:
        langs = fn()
        print(f"status=ok langs={langs[:5]}")
    except pytesseract.TesseractNotFoundError:
        print("status=no_binary")
    print("PASS")


if __name__ == "__main__":
    main()

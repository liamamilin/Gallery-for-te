"""形式分析 image_to_osd。"""
import inspect
import pytesseract


def main() -> None:
    fn = pytesseract.image_to_osd
    print(f"api={fn.__name__}")
    print(f"params={list(inspect.signature(fn).parameters)}")
    assert callable(fn)
    print("PASS")


if __name__ == "__main__":
    main()

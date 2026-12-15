"""形式分析 image_to_boxes。"""
import inspect
import pytesseract


def main() -> None:
    fn = pytesseract.image_to_boxes
    sig = inspect.signature(fn)
    print(f"params={list(sig.parameters)}")
    doc = (inspect.getdoc(fn) or "")[:120]
    print(f"doc_prefix={doc!r}")
    assert "image" in sig.parameters
    print("PASS")


if __name__ == "__main__":
    main()

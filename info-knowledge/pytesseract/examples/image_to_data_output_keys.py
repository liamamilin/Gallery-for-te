"""形式分析 image_to_data / Output。"""
import inspect
import pytesseract
from pytesseract import Output


EXPECTED = ["level", "page_num", "block_num", "par_num", "line_num", "word_num",
            "left", "top", "width", "height", "conf", "text"]


def main() -> None:
    assert hasattr(Output, "DICT")
    sig = inspect.signature(pytesseract.image_to_data)
    assert "output_type" in sig.parameters
    # 官方 DICT 列名（形式约定，非实测 OCR）
    print(f"dict_keys={EXPECTED}")
    print(f"output_types={[x for x in dir(Output) if x.isupper()]}")
    print("PASS")


if __name__ == "__main__":
    main()

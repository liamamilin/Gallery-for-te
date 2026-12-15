"""形式分析 image_to_string 签名。"""
import inspect
import pytesseract


def main() -> None:
    sig = inspect.signature(pytesseract.image_to_string)
    params = list(sig.parameters)
    print(f"params={params}")
    for name in ("image", "lang", "config", "timeout"):
        assert name in params, name
    print("PASS")


if __name__ == "__main__":
    main()

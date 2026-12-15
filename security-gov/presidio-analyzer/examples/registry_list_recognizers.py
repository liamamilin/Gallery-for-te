"""列出 RecognizerRegistry 中识别器名称。"""
from _gallery_runtime import make_analyzer

def main() -> None:
    names = sorted({r.name for r in make_analyzer().registry.recognizers})
    print(len(names))
    print(names[:8])
    assert len(names) >= 5
    print("PASS")

if __name__ == "__main__":
    main()

"""整理 tesseract config 字符串（形式分析）。"""

PSM = {
    3: "全自动分页（默认）",
    6: "假定单一均匀文字块",
    7: "将图像视为单行文本",
    11: "稀疏文本",
}
OEM = {0: "Legacy", 1: "LSTM", 2: "Legacy+LSTM", 3: "默认"}


def main() -> None:
    config = "--oem 3 --psm 6"
    print(f"config={config}")
    print(f"psm_meanings={PSM}")
    print(f"oem_meanings={OEM}")
    assert "--psm" in config and "--oem" in config
    print("PASS")


if __name__ == "__main__":
    main()

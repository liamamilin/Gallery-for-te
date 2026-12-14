"""Path 拼接与 resolve：定位 examples 目录的绝对路径。"""
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    examples = (root / "examples").resolve()
    print(examples)
    assert examples.is_dir()
    assert examples.name == "examples"
    print("PASS")


if __name__ == "__main__":
    main()

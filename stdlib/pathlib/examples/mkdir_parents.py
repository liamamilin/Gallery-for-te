"""mkdir(parents=True, exist_ok=True)：创建嵌套输出目录。"""
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out = root / "fixtures" / "runs" / "2026-12-14" / "trace"
    out.mkdir(parents=True, exist_ok=True)
    assert out.is_dir()
    out.mkdir(parents=True, exist_ok=True)  # 幂等
    print(out.relative_to(root).as_posix())
    print("PASS")


if __name__ == "__main__":
    main()

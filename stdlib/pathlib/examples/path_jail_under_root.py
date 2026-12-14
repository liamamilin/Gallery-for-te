"""安全：拒绝 resolve 后逃出数据集根目录的用户路径。"""
from pathlib import Path


def safe_join(root: Path, user: str) -> Path:
    root = root.resolve()
    target = (root / user).resolve()
    if root not in target.parents and target != root:
        raise ValueError(f"path escapes root: {user}")
    return target


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "fixtures" / "jail"
    root.mkdir(parents=True, exist_ok=True)
    ok = safe_join(root, "docs/a.txt")
    print("ok", ok.relative_to(root).as_posix())
    try:
        safe_join(root, "../secrets.txt")
    except ValueError as e:
        print("blocked", e)
    else:
        raise AssertionError("应拦截")
    print("PASS")


if __name__ == "__main__":
    main()

"""TemporaryDirectory + Path：临时工作区处理完自动清理。"""
import tempfile
from pathlib import Path


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="agent-") as td:
        work = Path(td)
        p = work / "out.json"
        p.write_text('{"ok": true}', encoding="utf-8")
        assert p.exists()
        print("temp", work.name, "has", p.name)
    assert not Path(td).exists()
    print("PASS")


if __name__ == "__main__":
    main()

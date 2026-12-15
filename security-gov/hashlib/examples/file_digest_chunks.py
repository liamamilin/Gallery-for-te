"""分块 update 计算文件 SHA-256，与一次性读入结果一致。"""
import hashlib
from pathlib import Path

def main() -> None:
    path = Path(__file__).resolve().parents[1] / "fixtures" / "sample.bin"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"chunk-a" * 1000 + b"chunk-b" * 500)
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            block = f.read(64)
            if not block:
                break
            h.update(block)
    chunked = h.hexdigest()
    assert chunked == hashlib.sha256(path.read_bytes()).hexdigest()
    print(chunked)
    print("PASS")

if __name__ == "__main__":
    main()

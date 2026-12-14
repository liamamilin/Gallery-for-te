"""临时脚本：把共享 Mock 块拼进各 examples/*.py（交付前删除 .scratch/）。"""
import pathlib
root = pathlib.Path(__file__).resolve().parents[1]
mock = (root / ".scratch/mock_block.txt").read_text().rstrip() + "\n"
out = root / "examples"; out.mkdir(exist_ok=True)
for f in sorted((root / ".scratch/src").glob("*.py")):
    s = f.read_text(); assert "# @@MOCK@@" in s, f
    (out / f.name).write_text(s.replace("# @@MOCK@@", mock.rstrip()))
    print("wrote", f.name)

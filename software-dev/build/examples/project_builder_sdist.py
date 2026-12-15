"""ProjectBuilder API：构建 sdist。"""
from __future__ import annotations

from pathlib import Path

from build import ProjectBuilder

from _util import outdir_under, prepare_srcdir


def main() -> None:
    src = prepare_srcdir()
    out = outdir_under(src)
    builder = ProjectBuilder(str(src))
    name = builder.build("sdist", str(out))
    cand = list(Path(out).glob("*.tar.gz"))
    assert cand, name
    print("api sdist", cand[0].name)
    print("api sdist ok")
    print("PASS")


if __name__ == "__main__":
    main()

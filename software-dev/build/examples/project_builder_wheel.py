"""ProjectBuilder API：构建 wheel。"""
from __future__ import annotations

from pathlib import Path

from build import ProjectBuilder

from _util import outdir_under, prepare_srcdir


def main() -> None:
    src = prepare_srcdir()
    out = outdir_under(src)
    builder = ProjectBuilder(str(src))
    wheel_name = builder.build("wheel", str(out))
    path = Path(out) / Path(wheel_name).name if not Path(wheel_name).is_absolute() else Path(wheel_name)
    if not path.exists():
        # build() may return absolute path or filename
        cand = list(Path(out).glob("*.whl"))
        assert cand, wheel_name
        path = cand[0]
    print("api wheel", path.name)
    assert path.suffix == ".whl" or path.name.endswith(".whl")
    print("api wheel ok")
    print("PASS")


if __name__ == "__main__":
    main()

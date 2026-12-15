"""get_requires_for_build / build_system_requires：查询构建依赖。"""
from __future__ import annotations

from build import ProjectBuilder

from _util import prepare_srcdir


def main() -> None:
    src = prepare_srcdir()
    builder = ProjectBuilder(str(src))
    system = sorted(builder.build_system_requires)
    req_wheel = sorted(builder.get_requires_for_build("wheel"))
    req_sdist = sorted(builder.get_requires_for_build("sdist"))
    print("build_system_requires", system)
    print("wheel_requires", req_wheel)
    print("sdist_requires", req_sdist)
    # pyproject [build-system].requires 在 build_system_requires；
    # 额外动态依赖由 get_requires_for_build 返回（本 fixture 为空）。
    blob = " ".join(system).lower()
    assert "setuptools" in blob
    assert isinstance(req_wheel, list) and isinstance(req_sdist, list)
    print("requires ok")
    print("PASS")


if __name__ == "__main__":
    main()

"""演示 CodeAgent 默认导入白名单与 additional_authorized_imports。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents.local_python_executor import BASE_BUILTIN_MODULES, LocalPythonExecutor

from _gallery_runtime import apply_ollama_env


def try_exec(code: str, authorized: list[str] | None = None) -> str:
    """在与 CodeAgent 相同的本地解释器里执行一段代码，捕获结果或错误。"""
    extras = list(authorized or [])
    exe = LocalPythonExecutor(additional_authorized_imports=extras)
    exe.send_tools({})
    try:
        result = exe(code)
        return f"OK logs={result.logs!r} output={result.output!r}"
    except Exception as exc:  # noqa: BLE001 — 案例需展示拦截错误
        return f"BLOCKED/ERROR: {type(exc).__name__}: {exc}"


def main() -> None:
    apply_ollama_env()
    print("=== 默认授权模块 ===")
    print(sorted(BASE_BUILTIN_MODULES))

    print("\n=== 1) 默认允许: math ===")
    print(try_exec("import math\nprint(math.sqrt(144))"))

    print("\n=== 2) 默认拒绝: json（未在白名单）===")
    print(try_exec("import json\nprint(json.dumps({'a': 1}))"))

    print("\n=== 3) 显式授权 json 后可通过 ===")
    print(
        try_exec(
            "import json\nprint(json.dumps({'a': 1}))",
            authorized=["json"],
        )
    )

    print("\n=== 说明 ===")
    print(
        "CodeAgent(additional_authorized_imports=['json']) 会把 json 加入白名单；"
        "不要授权 os/subprocess 等危险模块。"
    )


if __name__ == "__main__":
    main()

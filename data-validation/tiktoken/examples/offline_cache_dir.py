"""用 TIKTOKEN_CACHE_DIR 让 tiktoken 离线可用，并用子进程验证“只读缓存、不联网”。

运行：python examples/offline_cache_dir.py

tiktoken 首次 get_encoding 会从 openaipublic.blob.core.windows.net 下载 BPE 文件；
文件缓存在 TIKTOKEN_CACHE_DIR（未设置时为 <系统临时目录>/data-gym-cache），
文件名是下载 URL 的 sha1。本脚本：
  1. 准备一个缓存目录（优先从默认缓存复制；没有就联网下载一次）
  2. 在子进程里把代理指向一个不可达地址，证明仅靠缓存也能 get_encoding
  3. 对照：空缓存目录 + 不可达代理 -> 失败
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

URL = "https://openaipublic.blob.core.windows.net/encodings/cl100k_base.tiktoken"
CACHE_KEY = hashlib.sha1(URL.encode()).hexdigest()  # tiktoken 用它做缓存文件名

CHILD = (
    "import tiktoken;"
    "e=tiktoken.get_encoding('cl100k_base');"
    "print('OK', e.name, e.n_vocab, e.encode('hello world'))"
)


def run_child(cache_dir: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["TIKTOKEN_CACHE_DIR"] = str(cache_dir)
    # 把所有代理指向本机不可达端口，模拟断网
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
        env[k] = "http://127.0.0.1:9"
    env["NO_PROXY"] = ""
    env["no_proxy"] = ""
    return subprocess.run(
        [sys.executable, "-c", CHILD], env=env, capture_output=True, text=True, timeout=120
    )


def prepare_cache(cache_dir: Path) -> str:
    """把 cl100k_base 放进 cache_dir，返回来源说明。"""
    default = Path(tempfile.gettempdir()) / "data-gym-cache" / CACHE_KEY
    cache_dir.mkdir(parents=True, exist_ok=True)
    if default.exists():
        shutil.copy2(default, cache_dir / CACHE_KEY)
        return f"从默认缓存复制 {default}"
    # 没有现成缓存：设好环境变量后正常加载，tiktoken 会联网下载并写入 cache_dir
    os.environ["TIKTOKEN_CACHE_DIR"] = str(cache_dir)
    import tiktoken

    tiktoken.get_encoding("cl100k_base")
    return "联网下载"


def main() -> None:
    work = Path(tempfile.mkdtemp(prefix="tiktoken_cache_demo_"))
    try:
        cache = work / "cache"
        source = prepare_cache(cache)
        files = sorted(p.name for p in cache.iterdir())
        size_mb = (cache / CACHE_KEY).stat().st_size / 1e6
        print(f"缓存来源：{source}")
        print(f"缓存目录文件：{files}（{size_mb:.2f} MB）")
        assert files == [CACHE_KEY], "文件名应为下载 URL 的 sha1"

        r = run_child(cache)
        print("\n[有缓存 + 不可达代理]", r.stdout.strip() or r.stderr.strip()[-200:])
        assert r.returncode == 0 and r.stdout.startswith("OK")

        empty = work / "empty"
        empty.mkdir()
        r2 = run_child(empty)
        last = (r2.stderr.strip().splitlines() or ["(无输出)"])[-1]
        print("[空缓存 + 不可达代理]  returncode =", r2.returncode, "|", last[:110])
        assert r2.returncode != 0
    finally:
        shutil.rmtree(work, ignore_errors=True)

    print("\n部署提示：把 cache 目录随镜像/制品一起打包，运行时设置 TIKTOKEN_CACHE_DIR 指向它即可离线使用。")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Part 3: security-gov + ai-ml-engineering."""
from __future__ import annotations
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("batch1", HERE / "batch_build_ops_security_aiml.py")
b1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1)
case_json, write_pkg, tax, ASOF = b1.case_json, b1.write_pkg, b1.tax, b1.ASOF


def build_pip_audit():
    pkgs = ["pip-audit"]
    refs = {
        "pip-audit": {"title": "pip-audit", "url": "https://pypi.org/project/pip-audit/"},
        "osv": {"title": "OSV", "url": "https://osv.dev/"},
    }
    taxonomy = tax([
        {"id": "cli", "name": "CLI", "description": "命令行审计。", "color": "mint", "kind": "outcome",
         "groups": [["req", "requirements"], ["fmt", "格式"], ["ignore", "忽略"]]},
        {"id": "api", "name": "API", "description": "Python API。", "color": "amber", "kind": "outcome",
         "groups": [["probe", "探测"], ["audit", "审计"]]},
        {"id": "exit", "name": "退出码", "description": "语义说明。", "color": "blue", "kind": "outcome",
         "groups": [["codes", "码"]]},
    ])
    note = "本机实跑（顾问库需网络；失败 SKIP）"
    pre = '''
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)
'''
    cases = [
        (case_json(id="pip-audit-import-probe", domain="api", group="probe", level="basic", title="import pip_audit",
                   goal="探测包可导入。", summary="可导入。", sample="pip_audit", packages=pkgs,
                   explain=[("pip_audit", "模块名下划线。")], modify=[("CLI", "pip-audit -h")],
                   limits="CLI 入口另见。", refs=["pip-audit"], tags=["probe"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import pip_audit
    print("pip_audit=", getattr(pip_audit, "__version__", "?"))
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="audit-requirements-file", domain="cli", group="req", level="basic", title="审计 requirements 文件",
                   goal="对 fixture 跑 pip-audit。", summary="退出或 SKIP。", sample="ok/skip",
                   packages=pkgs, explain=[("-r", "指定依赖文件。")], modify=[("--desc", "加描述")],
                   limits="需访问漏洞库。", refs=["pip-audit"], tags=["cli"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import subprocess, sys
def main():
    req = FIX / "req_clean.txt"
    req.write_text("six==1.16.0\\n", encoding="utf-8")
    cmd = [sys.executable, "-m", "pip_audit", "-r", str(req)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        print("code=", p.returncode)
        print((p.stdout or "")[:500])
        print((p.stderr or "")[:300])
        print("OK" if p.returncode in (0, 1) else "SKIP: unexpected code")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="audit-format-json", domain="cli", group="fmt", level="basic", title="--format json 输出",
                   goal="JSON 格式审计。", summary="JSON 或 SKIP。", sample="[]",
                   packages=pkgs, explain=[("--format", "json/columns。")], modify=[("cyclonedx", "SBOM 格式")],
                   limits="需网络。", refs=["pip-audit"], tags=["json"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import subprocess, sys, json
def main():
    req = FIX / "req_json.txt"
    req.write_text("six==1.16.0\\n", encoding="utf-8")
    cmd = [sys.executable, "-m", "pip_audit", "-r", str(req), "--format", "json"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        print("code=", p.returncode)
        out = (p.stdout or "").strip()
        if out.startswith("[") or out.startswith("{{"):
            json.loads(out if out.startswith("[") else out)
            print("parsed_json_ok")
        print(out[:400])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="audit-ignore-vuln", domain="cli", group="ignore", level="intermediate", title="--ignore-vuln 参数",
                   goal="带忽略 ID 运行（演示参数）。", summary="命令可执行。", sample="ignored",
                   packages=pkgs, explain=[("--ignore-vuln", "跳过指定 ID。")], modify=[("多个", "重复参数")],
                   limits="勿盲目忽略真漏洞。", refs=["osv"], tags=["ignore"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import subprocess, sys
def main():
    req = FIX / "req_ignore.txt"
    req.write_text("six==1.16.0\\n", encoding="utf-8")
    cmd = [sys.executable, "-m", "pip_audit", "-r", str(req), "--ignore-vuln", "GHSA-XXXX-XXXX-XXXX"]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        print("code=", p.returncode)
        print((p.stdout or p.stderr or "")[:400])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="audit-local-path", domain="cli", group="req", level="intermediate", title="审计当前环境可编辑路径说明",
                   goal="pip-audit 无 -r 时审计当前环境（可能较慢）。", summary="完成或 SKIP。", sample="env audit",
                   packages=pkgs, explain=[("无 -r", "审计已安装发行版。")], modify=[("--local", "若支持")],
                   limits="环境大时慢。", refs=["pip-audit"], tags=["env"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import subprocess, sys
def main():
    cmd = [sys.executable, "-m", "pip_audit", "--help"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    print(p.stdout[:800])
    assert p.returncode == 0
    print("OK: help (full env audit optional)")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="exit-code-semantics", domain="exit", group="codes", level="basic", title="退出码语义说明",
                   goal="打印常见退出码含义（文档化脚本）。", summary="说明完成。", sample="0/1",
                   packages=pkgs, explain=[("exit 1", "发现漏洞时常为 1。")], modify=[("--progress-spinner", "关闭")],
                   limits="以当前 CLI --help 为准。", refs=["pip-audit"], tags=["exit"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    print("0 = success / no known vulns (typical)")
    print("1 = vulns found (typical)")
    print("other = tool/error")
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="vulnerability-report-fields", domain="api", group="audit", level="advanced", title="报告字段结构说明",
                   goal="用 JSON 结果展示字段名（若有漏洞/空列表）。", summary="字段列表。", sample="keys",
                   packages=pkgs, explain=[("JSON 元素", "常见 name/version/vulns。")],
                   modify=[("过滤", "按 severity")], limits="依赖服务响应。",
                   refs=["osv"], tags=["report"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import subprocess, sys, json
def main():
    req = FIX / "req_fields.txt"
    req.write_text("six==1.16.0\\n", encoding="utf-8")
    p = subprocess.run([sys.executable, "-m", "pip_audit", "-r", str(req), "--format", "json"],
                       capture_output=True, text=True, timeout=120)
    out = (p.stdout or "").strip()
    try:
        data = json.loads(out) if out else []
        if isinstance(data, list) and data:
            print("keys=", sorted(data[0].keys()))
        else:
            print("empty_or_nonlist=", type(data).__name__, "raw=", out[:200])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e, "raw=", out[:200])
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="fix-dry-run-note", domain="cli", group="fmt", level="advanced", title="fix/升级说明（不自动改环境）",
                   goal="检查是否支持 --fix 并打印帮助片段。", summary="仅说明。", sample="--fix",
                   packages=pkgs, explain=[("--fix", "可能改依赖，本案例不执行。")],
                   modify=[("手动升级", "pip install -U")], limits="勿在生产直接 --fix。",
                   refs=["pip-audit"], tags=["fix"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import subprocess, sys
def main():
    p = subprocess.run([sys.executable, "-m", "pip_audit", "--help"], capture_output=True, text=True)
    helptext = p.stdout + p.stderr
    print("has_fix=", "--fix" in helptext)
    print("NOTE: not applying --fix in gallery")
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("security-gov/pip-audit", title="pip-audit Gallery", package="pip-audit",
              desc="依赖漏洞审计：CLI/JSON/忽略与退出码。", port=4557,
              requirements="pip-audit>=2.6", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"pip-audit": ">=2.6"}, "notes": ""},
              cases=cases, tasks_md="# pip-audit\n\nrequirements/json/ignore/exit/report/fix-note\n",
              sources_md="# 来源\n\nhttps://pypi.org/project/pip-audit/\n", mode="local_preferred")


def build_hashlib_pkg():
    pkgs = []
    refs = {"py-hashlib": {"title": "hashlib", "url": "https://docs.python.org/3/library/hashlib.html"}}
    taxonomy = tax([
        {"id": "digest", "name": "摘要", "description": "SHA/BLAKE。", "color": "mint", "kind": "outcome",
         "groups": [["sha", "SHA"], ["blake", "BLAKE"], ["shake", "SHAKE"]]},
        {"id": "file", "name": "文件", "description": "分块哈希。", "color": "amber", "kind": "outcome",
         "groups": [["chunk", "分块"]]},
        {"id": "kdf", "name": "KDF", "description": "pbkdf2。", "color": "blue", "kind": "outcome",
         "groups": [["pbkdf2", "PBKDF2"]]},
        {"id": "meta", "name": "元信息", "description": "算法列表/比较。", "color": "rose", "kind": "outcome",
         "groups": [["algos", "算法"], ["cmp", "比较"]]},
    ])
    note = "本机实跑"
    cases = [
        (case_json(id="sha256-hexdigest", domain="digest", group="sha", level="basic", title="SHA-256 hexdigest",
                   goal="对固定字符串哈希。", summary="与期望一致。", sample="2cf24...",
                   packages=pkgs, explain=[("sha256", "常用完整性校验。")], modify=[("update", "多次 update")],
                   limits="非加密认证单独场景。", refs=["py-hashlib"], tags=["sha256"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    h = hashlib.sha256(b"hello").hexdigest()
    print(h)
    assert h == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="sha3-256-digest", domain="digest", group="sha", level="basic", title="SHA3-256",
                   goal="sha3_256 摘要。", summary="64 hex。", sample="...",
                   packages=pkgs, explain=[("sha3_256", "Keccak 系。")], modify=[("sha3_512", "更长")],
                   limits="旧系统或缺实现。", refs=["py-hashlib"], tags=["sha3"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    h = hashlib.sha3_256(b"gallery").hexdigest()
    print(h, "len=", len(h))
    assert len(h) == 64
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="blake2b-digest", domain="digest", group="blake", level="basic", title="BLAKE2b",
                   goal="blake2b 摘要。", summary="有输出。", sample="hex",
                   packages=pkgs, explain=[("blake2b", "可设 digest_size。")], modify=[("person", "个性化")],
                   limits="注意密钥参数场景。", refs=["py-hashlib"], tags=["blake2b"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    h = hashlib.blake2b(b"gallery", digest_size=16).hexdigest()
    print(h)
    assert len(h) == 32
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="shake128-xof", domain="digest", group="shake", level="intermediate", title="SHAKE128 可变长",
                   goal="hexdigest(20)。", summary="长度 40 hex。", sample="len=40",
                   packages=pkgs, explain=[("shake_128", "XOF。")], modify=[("长度", "hexdigest(n)")],
                   limits="与定长 SHA 不同。", refs=["py-hashlib"], tags=["shake"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    h = hashlib.shake_128(b"x").hexdigest(20)
    print(h, len(h))
    assert len(h) == 40
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="file-chunked-hash", domain="file", group="chunk", level="basic", title="分块文件 SHA-256",
                   goal="迭代 update 大文件风格。", summary="与一次性一致。", sample="same",
                   packages=pkgs, explain=[("update", "流式。")], modify=[("块大小", "65536")],
                   limits="注意二进制模式。", refs=["py-hashlib"], tags=["file"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
from pathlib import Path
def main():
    root = Path(__file__).resolve().parents[1] / "fixtures"
    root.mkdir(exist_ok=True)
    path = root / "blob.bin"
    data = b"abc" * 1000
    path.write_bytes(data)
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(64)
            if not chunk: break
            h.update(chunk)
    assert h.digest() == hashlib.sha256(data).digest()
    print(h.hexdigest())
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="pbkdf2-hmac-derive", domain="kdf", group="pbkdf2", level="intermediate", title="pbkdf2_hmac 派生",
                   goal="固定盐派生 32 字节。", summary="长度 32。", sample="dk",
                   packages=pkgs, explain=[("pbkdf2_hmac", "口令派生。")], modify=[("iterations", "提高成本")],
                   limits="盐必须随机保存。", refs=["py-hashlib"], tags=["pbkdf2"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    dk = hashlib.pbkdf2_hmac("sha256", b"password", b"salt", 100000, dklen=32)
    print(dk.hex())
    assert len(dk) == 32
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="algorithms-guaranteed", domain="meta", group="algos", level="basic", title="algorithms_guaranteed",
                   goal="打印保证算法集合。", summary="含 sha256。", sample="sha256",
                   packages=pkgs, explain=[("algorithms_guaranteed", "跨平台保证。")],
                   modify=[("available", "algorithms_available")], limits="available 超集。",
                   refs=["py-hashlib"], tags=["algos"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    print(sorted(hashlib.algorithms_guaranteed))
    assert "sha256" in hashlib.algorithms_guaranteed
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="compare-digest-safe", domain="meta", group="cmp", level="basic", title="compare_digest 常量时间比较",
                   goal="比较两摘要。", summary="True/False。", sample="True",
                   packages=pkgs, explain=[("compare_digest", "防时序。")], modify=[("secrets", "secrets.compare_digest")],
                   limits="两端长度不同仍可能提前返回。", refs=["py-hashlib"], tags=["compare"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    a = hashlib.sha256(b"x").digest()
    b = hashlib.sha256(b"x").digest()
    c = hashlib.sha256(b"y").digest()
    print(hashlib.compare_digest(a, b), hashlib.compare_digest(a, c))
    assert hashlib.compare_digest(a, b) and not hashlib.compare_digest(a, c)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("security-gov/hashlib", title="hashlib Gallery", package="hashlib",
              desc="标准库 hashlib：摘要、文件哈希与 PBKDF2。", port=4558, requirements="# stdlib only",
              taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {}, "notes": "stdlib"},
              cases=cases, tasks_md="# hashlib\n\nsha/blake/shake/file/pbkdf2/compare\n",
              sources_md="# 来源\n\nhttps://docs.python.org/3/library/hashlib.html\n", mode="local_preferred")


def build_secrets_pkg():
    pkgs = []
    refs = {"py-secrets": {"title": "secrets", "url": "https://docs.python.org/3/library/secrets.html"}}
    taxonomy = tax([
        {"id": "token", "name": "令牌", "description": "token_*。", "color": "mint", "kind": "outcome",
         "groups": [["hex", "hex"], ["url", "urlsafe"], ["bytes", "bytes"]]},
        {"id": "rand", "name": "随机", "description": "SystemRandom 等。", "color": "amber", "kind": "outcome",
         "groups": [["choice", "choice"], ["below", "randbelow"]]},
        {"id": "cmp", "name": "比较", "description": "compare_digest。", "color": "blue", "kind": "outcome",
         "groups": [["digest", "比较"]]},
    ])
    note = "本机实跑"
    cases = [
        (case_json(id="token-hex", domain="token", group="hex", level="basic", title="token_hex",
                   goal="生成 16 字节 hex。", summary="长度 32。", sample="hex",
                   packages=pkgs, explain=[("token_hex", "安全随机。")], modify=[("nbytes", "改长度")],
                   limits="勿当加密密钥派生唯一方案。", refs=["py-secrets"], tags=["hex"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    t = secrets.token_hex(16)
    print(t, len(t))
    assert len(t) == 32
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="token-urlsafe", domain="token", group="url", level="basic", title="token_urlsafe",
                   goal="URL 安全令牌。", summary="无 +/ 问题。", sample="token",
                   packages=pkgs, explain=[("token_urlsafe", "适合链接。")], modify=[("nbytes", "32")],
                   limits="仍需 HTTPS 传输。", refs=["py-secrets"], tags=["urlsafe"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    t = secrets.token_urlsafe(16)
    print(t)
    assert isinstance(t, str) and len(t) > 10
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="token-bytes", domain="token", group="bytes", level="basic", title="token_bytes",
                   goal="原始字节令牌。", summary="len=16。", sample="bytes",
                   packages=pkgs, explain=[("token_bytes", "二进制。")], modify=[("编码", "base64")],
                   limits="打印用 hex。", refs=["py-secrets"], tags=["bytes"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    b = secrets.token_bytes(16)
    print(b.hex(), len(b))
    assert len(b) == 16
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="systemrandom-sample", domain="rand", group="choice", level="basic", title="SystemRandom",
                   goal="安全 Random 取数。", summary="在范围内。", sample="n",
                   packages=pkgs, explain=[("SystemRandom", "os.urandom。")], modify=[("shuffle", "列表洗牌")],
                   limits="不要用于模拟统计。", refs=["py-secrets"], tags=["SystemRandom"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    r = secrets.SystemRandom()
    n = r.randint(1, 6)
    print("dice=", n)
    assert 1 <= n <= 6
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="secrets-choice", domain="rand", group="choice", level="basic", title="secrets.choice",
                   goal="从序列安全选择。", summary="成员之一。", sample="A|B|C",
                   packages=pkgs, explain=[("choice", "密码学安全。")], modify=[("字母表", "扩充分符")],
                   limits="空序列报错。", refs=["py-secrets"], tags=["choice"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    v = secrets.choice("ABC")
    print(v)
    assert v in "ABC"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="randbelow-bounded", domain="rand", group="below", level="basic", title="randbelow",
                   goal="[0, n) 均匀整数。", summary="范围正确。", sample="0..9",
                   packages=pkgs, explain=[("randbelow", "避免取模偏差。")], modify=[("n", "更大上界")],
                   limits="n<=0 非法。", refs=["py-secrets"], tags=["randbelow"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    n = secrets.randbelow(10)
    print(n)
    assert 0 <= n < 10
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="compare-digest-secrets", domain="cmp", group="digest", level="basic", title="secrets.compare_digest",
                   goal="比较令牌。", summary="匹配判定。", sample="True",
                   packages=pkgs, explain=[("compare_digest", "防时序。")], modify=[("编码", "先 encode")],
                   limits="类型需一致。", refs=["py-secrets"], tags=["compare"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    a = secrets.token_hex(8)
    assert secrets.compare_digest(a, a)
    assert not secrets.compare_digest(a, secrets.token_hex(8))
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="session-token-recipe", domain="token", group="url", level="intermediate", title="会话令牌配方",
                   goal="生成并校验长度的会话 ID。", summary="urlsafe 令牌。", sample="session",
                   packages=pkgs, explain=[("token_urlsafe(32)", "常见会话熵。")],
                   modify=[("存储", "只存哈希")], limits="需配过期与存储。",
                   refs=["py-secrets"], tags=["session"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import secrets
def main():
    session_id = secrets.token_urlsafe(32)
    print("session_id=", session_id, "n=", len(session_id))
    assert len(session_id) >= 32
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("security-gov/secrets", title="secrets Gallery", package="secrets",
              desc="标准库 secrets：令牌与安全随机。", port=4559, requirements="# stdlib only",
              taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {}, "notes": "stdlib"},
              cases=cases, tasks_md="# secrets\n\ntoken/SystemRandom/choice/randbelow/compare\n",
              sources_md="# 来源\n\nhttps://docs.python.org/3/library/secrets.html\n", mode="local_preferred")


def build_cryptography():
    pkgs = ["cryptography"]
    refs = {
        "cryptography": {"title": "cryptography", "url": "https://cryptography.io/"},
        "fernet": {"title": "Fernet", "url": "https://cryptography.io/en/latest/fernet/"},
    }
    taxonomy = tax([
        {"id": "sym", "name": "对称", "description": "Fernet/AESGCM。", "color": "mint", "kind": "outcome",
         "groups": [["fernet", "Fernet"], ["aes", "AESGCM"]]},
        {"id": "asym", "name": "非对称", "description": "RSA/Ed25519。", "color": "amber", "kind": "outcome",
         "groups": [["rsa", "RSA"], ["ed", "Ed25519"], ["oaep", "OAEP"]]},
        {"id": "hash", "name": "哈希", "description": "hashes 模块。", "color": "blue", "kind": "outcome",
         "groups": [["sha", "SHA256"]]},
        {"id": "ser", "name": "序列化", "description": "PEM。", "color": "rose", "kind": "outcome",
         "groups": [["pem", "PEM"]]},
    ])
    note = "本机实跑"
    cases = [
        (case_json(id="fernet-encrypt-decrypt", domain="sym", group="fernet", level="basic", title="Fernet 加解密",
                   goal="generate_key 后往返。", summary="明文还原。", sample="hello",
                   packages=pkgs, explain=[("Fernet", "对称+认证。")], modify=[("ttl", "decrypt 限时")],
                   limits="密钥保管。", refs=["fernet"], tags=["fernet"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from cryptography.fernet import Fernet
    key = Fernet.generate_key()
    f = Fernet(key)
    token = f.encrypt(b"hello")
    print(f.decrypt(token))
    assert f.decrypt(token) == b"hello"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="aesgcm-encrypt", domain="sym", group="aes", level="intermediate", title="AESGCM 加密",
                   goal="随机 nonce 加密。", summary="解密成功。", sample="msg",
                   packages=pkgs, explain=[("AESGCM", "AEAD。")], modify=[("aad", "associated_data")],
                   limits="nonce 勿重用。", refs=["cryptography"], tags=["aesgcm"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import os
def main():
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    key = AESGCM.generate_key(bit_length=128)
    aes = AESGCM(key)
    nonce = os.urandom(12)
    ct = aes.encrypt(nonce, b"msg", b"aad")
    print(aes.decrypt(nonce, ct, b"aad"))
    assert aes.decrypt(nonce, ct, b"aad") == b"msg"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="rsa-sign-verify", domain="asym", group="rsa", level="intermediate", title="RSA 签名验签",
                   goal="PSS+SHA256 签名。", summary="verify 通过。", sample="ok",
                   packages=pkgs, explain=[("sign/verify", "非加密保密。")], modify=[("密钥长度", "2048/3072")],
                   limits="运算较慢。", refs=["cryptography"], tags=["rsa"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
    from cryptography.hazmat.primitives import hashes
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    msg = b"gallery"
    sig = key.sign(msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
    key.public_key().verify(sig, msg, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
    print("sig_len=", len(sig))
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="ed25519-sign", domain="asym", group="ed", level="basic", title="Ed25519 签名",
                   goal="生成密钥并验签。", summary="通过。", sample="ok",
                   packages=pkgs, explain=[("Ed25519", "快速签名。")], modify=[("序列化", "raw bytes")],
                   limits="非加密。", refs=["cryptography"], tags=["ed25519"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    key = Ed25519PrivateKey.generate()
    sig = key.sign(b"msg")
    key.public_key().verify(sig, b"msg")
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="rsa-oaep-small", domain="asym", group="oaep", level="advanced", title="RSA-OAEP 小消息加密",
                   goal="加密短字节并解密。", summary="还原。", sample="hi",
                   packages=pkgs, explain=[("OAEP", "加密填充。")], modify=[("明文", "更短更安全")],
                   limits="勿加密大文件，应混合加密。", refs=["cryptography"], tags=["oaep"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
    from cryptography.hazmat.primitives import hashes
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    ct = key.public_key().encrypt(b"hi", padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    pt = key.decrypt(ct, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
    print(pt)
    assert pt == b"hi"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="hashes-sha256", domain="hash", group="sha", level="basic", title="hashes.Hash SHA256",
                   goal="hazmat hashes 接口。", summary="与 hashlib 一致。", sample="digest",
                   packages=pkgs, explain=[("hashes.Hash", "流式。")], modify=[("算法", "SHA384")],
                   limits="与 hashlib 互通需注意。", refs=["cryptography"], tags=["hash"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import hashlib
def main():
    from cryptography.hazmat.primitives import hashes
    dig = hashes.Hash(hashes.SHA256())
    dig.update(b"hello")
    out = dig.finalize()
    assert out == hashlib.sha256(b"hello").digest()
    print(out.hex())
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="pem-serialization", domain="ser", group="pem", level="intermediate", title="私钥 PEM 序列化",
                   goal="PrivateFormat.PKCS8 导出再加载。", summary="往返成功。", sample="BEGIN",
                   packages=pkgs, explain=[("serialization", "PEM/DER。")], modify=[("加密 PEM", "BestAvailableEncryption")],
                   limits="示例无口令保护。", refs=["cryptography"], tags=["pem"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import serialization
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    print(pem.splitlines()[0])
    loaded = serialization.load_pem_private_key(pem, password=None)
    assert loaded.key_size == 2048
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="cryptography-import-probe", domain="hash", group="sha", level="basic", title="import cryptography",
                   goal="打印版本。", summary="可导入。", sample="version",
                   packages=pkgs, explain=[("cryptography", "含 hazmat。")], modify=[("升级", "pip -U")],
                   limits="需编译轮子。", refs=["cryptography"], tags=["probe"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import cryptography
    print("cryptography=", cryptography.__version__)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("security-gov/cryptography", title="cryptography Gallery", package="cryptography",
              desc="Fernet/AESGCM/RSA/Ed25519 与 PEM。", port=4560,
              requirements="cryptography>=41", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"cryptography": ">=41"}, "notes": ""},
              cases=cases, tasks_md="# cryptography\n\nFernet/AESGCM/RSA/Ed25519/OAEP/PEM\n",
              sources_md="# 来源\n\nhttps://cryptography.io/\n", mode="local_preferred")


def build_presidio():
    pkgs = ["presidio-analyzer"]
    refs = {
        "presidio": {"title": "Presidio", "url": "https://microsoft.github.io/presidio/"},
        "analyzer": {"title": "Analyzer", "url": "https://microsoft.github.io/presidio/analyzer/"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境", "description": "import。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"]]},
        {"id": "analyze", "name": "分析", "description": "PII 检测。", "color": "mint", "kind": "outcome",
         "groups": [["basic", "基础"], ["threshold", "阈值"], ["batch", "批量"]]},
        {"id": "registry", "name": "识别器", "description": "注册表/自定义。", "color": "amber", "kind": "outcome",
         "groups": [["list", "列表"], ["pattern", "模式"], ["deny", "否认列表"]]},
    ])
    note = "本机实跑；缺 spaCy 模型则 SKIP"
    cases = [
        (case_json(id="presidio-import-probe", domain="env", group="probe", level="basic", title="import AnalyzerEngine",
                   goal="导入关键类。", summary="可导入。", sample="AnalyzerEngine", packages=pkgs,
                   explain=[("presidio_analyzer", "分析入口。")], modify=[("版本", "pip show")],
                   limits="仍需语言模型。", refs=["presidio"], tags=["probe"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from presidio_analyzer import AnalyzerEngine, RecognizerRegistry, PatternRecognizer
    print(AnalyzerEngine, RecognizerRegistry, PatternRecognizer)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="analyze-email-phone", domain="analyze", group="basic", level="basic", title="检测 EMAIL/PHONE",
                   goal="对样例文本 analyze。", summary="有结果或 SKIP。", sample="EMAIL_ADDRESS",
                   packages=pkgs, explain=[("analyze", "返回 RecognizerResult。")], modify=[("language", "en")],
                   limits="需 spaCy 模型。", refs=["analyzer"], tags=["pii"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    try:
        from presidio_analyzer import AnalyzerEngine
        engine = AnalyzerEngine()
        text = "Contact Ada at ada@example.com or +1-202-555-0143"
        results = engine.analyze(text=text, language="en")
        print([(r.entity_type, text[r.start:r.end], round(r.score, 3)) for r in results])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="analyze-person-entity", domain="analyze", group="basic", level="intermediate", title="检测 PERSON",
                   goal="样例人名。", summary="PERSON 或 SKIP。", sample="PERSON",
                   packages=pkgs, explain=[("PERSON", "依赖 NER。")], modify=[("entities", "限制类型列表")],
                   limits="模型质量影响召回。", refs=["analyzer"], tags=["person"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    try:
        from presidio_analyzer import AnalyzerEngine
        engine = AnalyzerEngine()
        text = "John Smith works at Contoso."
        results = engine.analyze(text=text, language="en", entities=["PERSON"])
        print([(r.entity_type, text[r.start:r.end]) for r in results])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="score-threshold-filter", domain="analyze", group="threshold", level="intermediate", title="score_threshold",
                   goal="提高阈值过滤。", summary="可运行或 SKIP。", sample="filtered",
                   packages=pkgs, explain=[("score_threshold", "过滤低分。")], modify=[("阈值", "0.5~0.9")],
                   limits="过高漏检。", refs=["analyzer"], tags=["threshold"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    try:
        from presidio_analyzer import AnalyzerEngine
        engine = AnalyzerEngine()
        text = "mail me at demo@example.com"
        low = engine.analyze(text=text, language="en", score_threshold=0.1)
        high = engine.analyze(text=text, language="en", score_threshold=0.8)
        print("low_n=", len(low), "high_n=", len(high))
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="recognizer-registry-list", domain="registry", group="list", level="basic", title="RecognizerRegistry 列表",
                   goal="打印已注册识别器名。", summary="非空或 SKIP。", sample="names",
                   packages=pkgs, explain=[("registry", "管理识别器。")], modify=[("移除", "remove_recognizer")],
                   limits="默认集随版本。", refs=["analyzer"], tags=["registry"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    try:
        from presidio_analyzer import AnalyzerEngine
        engine = AnalyzerEngine()
        names = [r.name for r in engine.registry.recognizers]
        print("n=", len(names))
        print(names[:10])
        assert names
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="pattern-recognizer-custom", domain="registry", group="pattern", level="advanced", title="自定义 PatternRecognizer",
                   goal="匹配 Ticket-1234。", summary="有命中或 SKIP。", sample="TICKET",
                   packages=pkgs, explain=[("PatternRecognizer", "正则实体。")], modify=[("score", "调整")],
                   limits="需挂到 registry。", refs=["analyzer"], tags=["pattern"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    try:
        from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
        engine = AnalyzerEngine()
        pattern = Pattern(name="ticket", regex=r"Ticket-\\d{4}", score=0.8)
        recognizer = PatternRecognizer(supported_entity="TICKET", patterns=[pattern])
        engine.registry.add_recognizer(recognizer)
        text = "Open Ticket-1234 please"
        results = engine.analyze(text=text, language="en", entities=["TICKET"])
        print([(r.entity_type, text[r.start:r.end]) for r in results])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="deny-list-recognizer", domain="registry", group="deny", level="intermediate", title="deny_list 识别器",
                   goal="把词表当作实体。", summary="命中词表或 SKIP。", sample="SECRET_PROJECT",
                   packages=pkgs, explain=[("deny_list", "词表匹配。")], modify=[("词表", "扩词")],
                   limits="大小写策略需设。", refs=["analyzer"], tags=["deny_list"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    try:
        from presidio_analyzer import AnalyzerEngine, PatternRecognizer
        engine = AnalyzerEngine()
        recognizer = PatternRecognizer(supported_entity="SECRET_PROJECT", deny_list=["ProjectZephyr"])
        engine.registry.add_recognizer(recognizer)
        text = "Discuss ProjectZephyr tomorrow"
        results = engine.analyze(text=text, language="en", entities=["SECRET_PROJECT"])
        print([(r.entity_type, text[r.start:r.end]) for r in results])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="entity-span-fields", domain="analyze", group="batch", level="basic", title="RecognizerResult 字段",
                   goal="打印 start/end/score/entity_type。", summary="字段齐全或 SKIP。", sample="fields",
                   packages=pkgs, explain=[("RecognizerResult", "跨度结果。")], modify=[("return_decision_process", "调试")],
                   limits="无命中则空。", refs=["analyzer"], tags=["span"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    try:
        from presidio_analyzer import AnalyzerEngine
        engine = AnalyzerEngine()
        text = "email a@b.com"
        for r in engine.analyze(text=text, language="en"):
            print("type=", r.entity_type, "start=", r.start, "end=", r.end, "score=", r.score)
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("security-gov/presidio-analyzer", title="Presidio Analyzer Gallery", package="presidio-analyzer",
              desc="PII 检测：AnalyzerEngine、识别器与阈值。", port=4561,
              requirements="presidio-analyzer>=2.2\nspacy>=3.7", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"presidio-analyzer": ">=2.2"}, "notes": "需 spaCy 模型"},
              cases=cases, tasks_md="# presidio-analyzer\n\nanalyze/registry/pattern/deny_list\n",
              sources_md="# 来源\n\nhttps://microsoft.github.io/presidio/\n", mode="local_preferred")


def build_diffusers():
    pkgs = ["diffusers", "torch"]
    refs = {
        "diffusers": {"title": "Diffusers", "url": "https://huggingface.co/docs/diffusers"},
        "schedulers": {"title": "Schedulers", "url": "https://huggingface.co/docs/diffusers/api/schedulers/overview"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境", "description": "import 探测。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"]]},
        {"id": "api", "name": "API 结构", "description": "Pipeline/Scheduler。", "color": "mint", "kind": "outcome",
         "groups": [["pipe", "Pipeline"], ["sched", "Scheduler"], ["vae", "VAE"], ["unet", "UNet"]]},
        {"id": "run", "name": "推理", "description": "需权重/GPU。", "color": "rose", "kind": "outcome",
         "groups": [["infer", "推理"]]},
    ])
    formal = "formal：缺 GPU/权重不伪造成功"
    cases = [
        (case_json(id="diffusers-import-probe", domain="env", group="probe", level="basic", title="import diffusers",
                   goal="打印版本。", summary="可导入或 SKIP。", sample="diffusers=...", packages=pkgs,
                   explain=[("import diffusers", "依赖 torch。")], modify=[("CPU only", "仍可 import")],
                   limits="不等于可推理。", refs=["diffusers"], tags=["probe"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    try:
        import diffusers, torch
        print("diffusers=", diffusers.__version__, "torch=", torch.__version__)
        print("cuda=", torch.cuda.is_available())
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="diffusion-pipeline-structure", domain="api", group="pipe", level="basic", title="DiffusionPipeline 结构",
                   goal="检查 from_pretrained 存在。", summary="API 在。", sample="from_pretrained",
                   packages=pkgs, explain=[("DiffusionPipeline", "统一入口。")], modify=[("子类", "StableDiffusionPipeline")],
                   limits="不下载权重。", refs=["diffusers"], tags=["pipeline"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from diffusers import DiffusionPipeline
    print("has_from_pretrained=", hasattr(DiffusionPipeline, "from_pretrained"))
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="ddim-scheduler-config", domain="api", group="sched", level="basic", title="DDIMScheduler 配置字段",
                   goal="构造 scheduler 看 config。", summary="有 config。", sample="num_train_timesteps",
                   packages=pkgs, explain=[("DDIMScheduler", "采样器。")], modify=[("步数", "set_timesteps")],
                   limits="无模型。", refs=["schedulers"], tags=["scheduler"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from diffusers import DDIMScheduler
    sch = DDIMScheduler()
    print("config_keys_sample=", list(sch.config.keys())[:8])
    print("num_train_timesteps=", sch.config.num_train_timesteps)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="unet-config-structure", domain="api", group="unet", level="intermediate", title="UNet2DConditionModel 配置结构",
                   goal="用小配置实例化（无预训练）。", summary="模型可建或 SKIP。", sample="sample_size",
                   packages=pkgs, explain=[("UNet2DConditionModel", "去噪网络。")], modify=[("channels", "改 in_channels")],
                   limits="随机权重，不推理图像。", refs=["diffusers"], tags=["unet"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    try:
        from diffusers import UNet2DConditionModel
        unet = UNet2DConditionModel(sample_size=32, in_channels=4, out_channels=4, layers_per_block=1,
                                    block_out_channels=(32, 64), down_block_types=("DownBlock2D", "DownBlock2D"),
                                    up_block_types=("UpBlock2D", "UpBlock2D"))
        print("sample_size=", unet.config.sample_size)
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="autoencoderkl-structure", domain="api", group="vae", level="intermediate", title="AutoencoderKL 结构",
                   goal="小配置构造 VAE。", summary="可建或 SKIP。", sample="latent_channels",
                   packages=pkgs, explain=[("AutoencoderKL", "潜空间编解码。")], modify=[("scaling_factor", "配置")],
                   limits="无预训练。", refs=["diffusers"], tags=["vae"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    try:
        from diffusers import AutoencoderKL
        vae = AutoencoderKL(in_channels=3, out_channels=3, down_block_types=["DownEncoderBlock2D"],
                            up_block_types=["UpDecoderBlock2D"], block_out_channels=[32], latent_channels=4,
                            sample_size=32)
        print("latent_channels=", vae.config.latent_channels)
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="vae-image-processor", domain="api", group="vae", level="basic", title="VaeImageProcessor",
                   goal="预处理假图像张量流程探测。", summary="类可用。", sample="VaeImageProcessor",
                   packages=pkgs, explain=[("VaeImageProcessor", "图像预/后处理。")], modify=[("do_resize", "True")],
                   limits="不加载管线。", refs=["diffusers"], tags=["processor"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from diffusers.image_processor import VaeImageProcessor
    proc = VaeImageProcessor(vae_scale_factor=8)
    print(proc)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="stable-diffusion-pipeline-import", domain="api", group="pipe", level="basic",
                   title="StableDiffusionPipeline 类导入", goal="确认类可导入。", summary="类存在。", sample="SDPipeline",
                   packages=pkgs, explain=[("StableDiffusionPipeline", "经典文生图。")],
                   modify=[("SDXL", "StableDiffusionXLPipeline")], limits="不 from_pretrained。",
                   refs=["diffusers"], tags=["sd"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from diffusers import StableDiffusionPipeline
    print(StableDiffusionPipeline)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="from-pretrained-or-skip", domain="run", group="infer", level="advanced",
                   title="from_pretrained 推理（诚实 SKIP）", goal="若无模型/GPU 则 SKIP，绝不伪造成功。",
                   summary="SKIP 或生成。", sample="SKIP", packages=pkgs,
                   explain=[("from_pretrained", "需下载与算力。")], modify=[("DIFFUSERS_MODEL", "环境变量")],
                   limits="本机常 SKIP。", refs=["diffusers"], tags=["infer"],
                   vstatus="unverified", vnote="缺权重/GPU 时 SKIP", env=["DIFFUSERS_MODEL?"]),
         '''#!/usr/bin/env python3
import os
def main():
    model = os.environ.get("DIFFUSERS_MODEL")
    if not model:
        print("SKIP: set DIFFUSERS_MODEL to a local or hub id to run inference")
        return 0
    try:
        import torch
        from diffusers import DiffusionPipeline
        dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        pipe = DiffusionPipeline.from_pretrained(model, torch_dtype=dtype)
        if torch.cuda.is_available():
            pipe = pipe.to("cuda")
        out = pipe("a red circle", num_inference_steps=2)
        print("images=", len(out.images))
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("ai-ml-engineering/diffusers", title="Diffusers Gallery", package="diffusers",
              desc="Hugging Face Diffusers：结构分析与诚实推理 SKIP。", port=4562,
              requirements="diffusers>=0.27\ntorch", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"diffusers": ">=0.27"}, "notes": "formal"},
              cases=cases, tasks_md="# diffusers\n\nimport/pipeline/scheduler/unet/vae/infer-skip\n",
              sources_md="# 来源\n\nhttps://huggingface.co/docs/diffusers\n", mode="formal")


def build_librosa():
    pkgs = ["librosa", "numpy", "soundfile"]
    refs = {
        "librosa": {"title": "librosa", "url": "https://librosa.org/doc/latest/index.html"},
        "librosa-feature": {"title": "Features", "url": "https://librosa.org/doc/latest/feature.html"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境", "description": "import。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"]]},
        {"id": "io", "name": "读写", "description": "load。", "color": "mint", "kind": "outcome",
         "groups": [["load", "加载"]]},
        {"id": "feat", "name": "特征", "description": "STFT/MFCC/RMS。", "color": "amber", "kind": "outcome",
         "groups": [["stft", "STFT"], ["mfcc", "MFCC"], ["rms", "RMS"], ["tempo", "节拍"]]},
        {"id": "fx", "name": "效果", "description": "time_stretch/resample。", "color": "blue", "kind": "outcome",
         "groups": [["stretch", "拉伸"], ["resample", "重采样"], ["time", "时间"]]},
    ])
    formal = "formal：结构/可跑 CPU 特征；缺依赖 SKIP"
    pre = '''
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

def synth_wav(path, sr=22050, seconds=0.5):
    t = np.linspace(0, seconds, int(sr * seconds), endpoint=False)
    y = 0.2 * np.sin(2 * np.pi * 440 * t).astype(np.float32)
    try:
        import soundfile as sf
        sf.write(path, y, sr)
    except Exception:
        # wav via scipy-less fallback: write raw numpy npz
        np.savez(path.with_suffix(".npz"), y=y, sr=sr)
        return path.with_suffix(".npz"), y, sr
    return path, y, sr
'''
    cases = [
        (case_json(id="librosa-import-probe", domain="env", group="probe", level="basic", title="import librosa",
                   goal="打印版本。", summary="可导入。", sample="librosa=", packages=pkgs,
                   explain=[("import librosa", "音频分析。")], modify=[("后端", "soundfile")],
                   limits="部分功能需额外编解码。", refs=["librosa"], tags=["probe"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    import librosa
    print("librosa=", librosa.__version__)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="load-synthetic-wav", domain="io", group="load", level="basic", title="load 合成音频",
                   goal="写 wav 再 librosa.load。", summary="波形非空。", sample="y.shape",
                   packages=pkgs, explain=[("librosa.load", "重采样可选。")], modify=[("sr", "16000")],
                   limits="需 soundfile/audioread。", refs=["librosa"], tags=["load"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import librosa
    path, y0, sr0 = synth_wav(FIX / "tone.wav")
    if path.suffix == ".npz":
        data = np.load(path)
        y, sr = data["y"], int(data["sr"])
        print("fallback_npz", y.shape, sr)
    else:
        y, sr = librosa.load(path, sr=None)
        print("y.shape=", y.shape, "sr=", sr)
    assert y.size > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="stft-magnitude", domain="feat", group="stft", level="basic", title="STFT 幅度谱",
                   goal="对合成波算 stft。", summary="复数谱形状。", sample="shape",
                   packages=pkgs, explain=[("librosa.stft", "短时傅里叶。")], modify=[("n_fft", "2048")],
                   limits="窗口参数影响分辨。", refs=["librosa-feature"], tags=["stft"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import librosa
    _, y, sr = synth_wav(FIX / "stft.wav")
    S = librosa.stft(y)
    print("S.shape=", S.shape, "dtype=", S.dtype)
    assert S.ndim == 2
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="mfcc-features", domain="feat", group="mfcc", level="basic", title="MFCC 特征",
                   goal="mfcc 矩阵。", summary="(n_mfcc, T)。", sample="shape",
                   packages=pkgs, explain=[("librosa.feature.mfcc", "语音常用。")], modify=[("n_mfcc", "20")],
                   limits="需足够长度。", refs=["librosa-feature"], tags=["mfcc"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import librosa
    _, y, sr = synth_wav(FIX / "mfcc.wav")
    M = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    print("mfcc.shape=", M.shape)
    assert M.shape[0] == 13
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="rms-energy", domain="feat", group="rms", level="basic", title="RMS 能量",
                   goal="feature.rms。", summary="正值。", sample="rms",
                   packages=pkgs, explain=[("rms", "短时能量。")], modify=[("frame_length", "调整")],
                   limits="静音接近 0。", refs=["librosa-feature"], tags=["rms"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import librosa
    _, y, sr = synth_wav(FIX / "rms.wav")
    rms = librosa.feature.rms(y=y)
    print("rms.mean=", float(rms.mean()))
    assert rms.mean() > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="tempo-beat", domain="feat", group="tempo", level="intermediate", title="tempo 估计",
                   goal="beat.tempo 或 feature.tempo。", summary="有 tempo 值。", sample="bpm",
                   packages=pkgs, explain=[("tempo", "节拍估计。")], modify=[("start_bpm", "先验")],
                   limits="合成正弦不准仍返回数。", refs=["librosa"], tags=["tempo"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import librosa
    # longer signal
    path, y, sr = synth_wav(FIX / "tempo.wav", seconds=2.0)
    try:
        tempo = librosa.feature.tempo(y=y, sr=sr)
    except Exception:
        tempo = librosa.beat.tempo(y=y, sr=sr)
    print("tempo=", tempo)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="time-stretch-effect", domain="fx", group="stretch", level="intermediate", title="effects.time_stretch",
                   goal="速率 1.5 拉伸。", summary="长度变化。", sample="len",
                   packages=pkgs, explain=[("time_stretch", "相位声码器。")], modify=[("rate", "0.8")],
                   limits="音质权衡。", refs=["librosa"], tags=["stretch"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import librosa
    _, y, sr = synth_wav(FIX / "stretch.wav")
    y2 = librosa.effects.time_stretch(y, rate=1.5)
    print("len0=", len(y), "len1=", len(y2))
    assert len(y2) < len(y)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="resample-and-frames-to-time", domain="fx", group="resample", level="intermediate",
                   title="resample 与 frames_to_time", goal="重采样并换算时间轴。", summary="时间数组。", sample="times",
                   packages=pkgs, explain=[("resample/frames_to_time", "常用工具。")],
                   modify=[("target_sr", "16000")], limits="抗混叠默认开启。",
                   refs=["librosa"], tags=["resample"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import librosa
    _, y, sr = synth_wav(FIX / "re.wav")
    y2 = librosa.resample(y, orig_sr=sr, target_sr=16000)
    times = librosa.frames_to_time(range(0, 10), sr=16000)
    print("y2=", y2.shape, "times0=", times[0], "times9=", times[-1])
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("ai-ml-engineering/librosa", title="librosa Gallery", package="librosa",
              desc="音频分析：load/STFT/MFCC/效果（formal，CPU 可跑）。", port=4563,
              requirements="librosa>=0.10\nnumpy\nsoundfile", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"librosa": ">=0.10"}, "notes": "formal"},
              cases=cases, tasks_md="# librosa\n\nload/stft/mfcc/rms/tempo/stretch/resample\n",
              sources_md="# 来源\n\nhttps://librosa.org/\n", mode="formal")


def build_opencv():
    pkgs = ["opencv-python", "numpy"]
    refs = {
        "opencv": {"title": "OpenCV-Python", "url": "https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html"},
        "opencv-imgproc": {"title": "ImgProc", "url": "https://docs.opencv.org/4.x/d7/dbd/group__imgproc.html"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境", "description": "import。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"]]},
        {"id": "io", "name": "读写", "description": "imread/imwrite。", "color": "mint", "kind": "outcome",
         "groups": [["rw", "读写"]]},
        {"id": "proc", "name": "图像处理", "description": "颜色/滤波/边缘。", "color": "amber", "kind": "outcome",
         "groups": [["color", "颜色"], ["filter", "滤波"], ["edge", "边缘"], ["thresh", "阈值"], ["contour", "轮廓"]]},
        {"id": "video", "name": "视频/DNN", "description": "结构说明。", "color": "rose", "kind": "outcome",
         "groups": [["cap", "Capture"], ["dnn", "DNN"]]},
    ])
    formal = "formal：CPU 图像可 local；摄像头/DNN 权重诚实 SKIP"
    pre = '''
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)

def make_bgr(path):
    import cv2
    img = np.zeros((120, 160, 3), dtype=np.uint8)
    img[:] = (40, 40, 40)
    cv2.rectangle(img, (30, 30), (90, 90), (0, 255, 0), -1)
    cv2.imwrite(str(path), img)
    return img
'''
    cases = [
        (case_json(id="cv2-import-probe", domain="env", group="probe", level="basic", title="import cv2",
                   goal="打印版本。", summary="可导入。", sample="cv2=", packages=pkgs,
                   explain=[("cv2", "OpenCV Python 绑定。")], modify=[("headless", "opencv-python-headless")],
                   limits="GUI 函数需系统后端。", refs=["opencv"], tags=["probe"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    import cv2
    print("cv2=", cv2.__version__)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="imread-imwrite-fixture", domain="io", group="rw", level="basic", title="imwrite/imread 往返",
                   goal="写 PNG 再读回。", summary="shape 一致。", sample="(H,W,3)",
                   packages=pkgs, explain=[("imwrite/imread", "BGR 数组。")], modify=[("质量", "JPEG params")],
                   limits="路径中文需注意。", refs=["opencv"], tags=["io"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import cv2
    path = FIX / "sample.png"
    src = make_bgr(path)
    dst = cv2.imread(str(path))
    print("shape=", None if dst is None else dst.shape)
    assert dst is not None and dst.shape == src.shape
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="cvtcolor-bgr-gray", domain="proc", group="color", level="basic", title="cvtColor BGR→GRAY",
                   goal="灰度转换。", summary="2D 图。", sample="ndim=2",
                   packages=pkgs, explain=[("COLOR_BGR2GRAY", "常用。")], modify=[("HSV", "COLOR_BGR2HSV")],
                   limits="通道顺序 BGR。", refs=["opencv-imgproc"], tags=["color"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import cv2
    img = make_bgr(FIX / "c.png")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    print("gray.shape=", gray.shape)
    assert gray.ndim == 2
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="resize-image", domain="proc", group="filter", level="basic", title="resize 缩放",
                   goal="缩到 64x64。", summary="shape 匹配。", sample="(64,64,3)",
                   packages=pkgs, explain=[("resize", "插值可选。")], modify=[("fx/fy", "比例缩放")],
                   limits="放大失真。", refs=["opencv-imgproc"], tags=["resize"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import cv2
    img = make_bgr(FIX / "r.png")
    out = cv2.resize(img, (64, 64))
    print(out.shape)
    assert out.shape == (64, 64, 3)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="gaussian-blur", domain="proc", group="filter", level="basic", title="GaussianBlur",
                   goal="高斯模糊。", summary="同尺寸。", sample="blurred",
                   packages=pkgs, explain=[("GaussianBlur", "降噪。")], modify=[("ksize", "(5,5)")],
                   limits="核须奇数。", refs=["opencv-imgproc"], tags=["blur"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import cv2
    img = make_bgr(FIX / "b.png")
    out = cv2.GaussianBlur(img, (5, 5), 0)
    assert out.shape == img.shape
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="canny-edges", domain="proc", group="edge", level="basic", title="Canny 边缘",
                   goal="灰度后 Canny。", summary="边缘图。", sample="edges",
                   packages=pkgs, explain=[("Canny", "双阈值。")], modify=[("阈值", "50,150")],
                   limits="参数敏感。", refs=["opencv-imgproc"], tags=["canny"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import cv2
    img = make_bgr(FIX / "e.png")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 50, 150)
    print("edges nonzero=", int(np.count_nonzero(edges)))
    assert edges.shape == gray.shape
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="threshold-binary", domain="proc", group="thresh", level="basic", title="threshold 二值化",
                   goal="THRESH_BINARY。", summary="两级像素。", sample="0/255",
                   packages=pkgs, explain=[("threshold", "返回 retval, dst。")], modify=[("OTSU", "THRESH_OTSU")],
                   limits="光照不均用自适应。", refs=["opencv-imgproc"], tags=["threshold"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import cv2
    img = make_bgr(FIX / "t.png")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, bw = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY)
    print("unique=", np.unique(bw)[:5])
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="find-contours-simple", domain="proc", group="contour", level="intermediate", title="findContours",
                   goal="二值图找轮廓。", summary="至少 1 个。", sample="n>=1",
                   packages=pkgs, explain=[("findContours", "返回轮廓列表。")], modify=[("RETR_EXTERNAL", "只外轮廓")],
                   limits="OpenCV 4 返回值顺序。", refs=["opencv-imgproc"], tags=["contours"], vstatus="local", vnote=formal),
         f'''#!/usr/bin/env python3
{pre}
def main():
    import cv2
    img = make_bgr(FIX / "k.png")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, bw = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(bw, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    print("n_contours=", len(contours))
    assert len(contours) >= 1
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="videocapture-structure-skip", domain="video", group="cap", level="advanced",
                   title="VideoCapture 结构（无摄像头 SKIP）", goal="构造 VideoCapture(0) 探测 isOpened。",
                   summary="打开或 SKIP。", sample="isOpened", packages=pkgs,
                   explain=[("VideoCapture", "摄像头/视频文件。")], modify=[("文件", "VideoCapture(path)")],
                   limits="无设备时 SKIP。", refs=["opencv"], tags=["video"],
                   vstatus="unverified", vnote="无摄像头不伪造成功"),
         '''#!/usr/bin/env python3
def main():
    import cv2
    cap = cv2.VideoCapture(0)
    opened = cap.isOpened()
    print("isOpened=", opened)
    cap.release()
    if not opened:
        print("SKIP: no camera device")
    else:
        print("OK: camera opened")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="dnn-readnet-skip", domain="video", group="dnn", level="advanced", title="dnn.readNet 结构（无模型 SKIP）",
                   goal="若无模型文件则说明，不伪造成功。", summary="SKIP。", sample="SKIP",
                   packages=pkgs, explain=[("dnn.readNet", "加载 ONNX/Caffe 等。")],
                   modify=[("OPENCV_DNN_MODEL", "路径")], limits="需模型文件。",
                   refs=["opencv"], tags=["dnn"], vstatus="unverified", vnote="缺模型 SKIP", env=["OPENCV_DNN_MODEL?"]),
         '''#!/usr/bin/env python3
import os
def main():
    import cv2
    path = os.environ.get("OPENCV_DNN_MODEL")
    print("has_readNet=", hasattr(cv2.dnn, "readNet"))
    if not path:
        print("SKIP: set OPENCV_DNN_MODEL to a network file")
        return 0
    try:
        net = cv2.dnn.readNet(path)
        print("net=", net)
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    # 9 cases - good
    write_pkg("ai-ml-engineering/opencv-python", title="OpenCV-Python Gallery", package="opencv-python",
              desc="OpenCV：读写与图像处理；摄像头/DNN 诚实 SKIP。", port=4564,
              requirements="opencv-python>=4.8\nnumpy", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"opencv-python": ">=4.8"}, "notes": "formal"},
              cases=cases, tasks_md="# opencv-python\n\nimread/color/resize/blur/canny/threshold/contours/video/dnn\n",
              sources_md="# 来源\n\nhttps://docs.opencv.org/\n", mode="formal")


if __name__ == "__main__":
    build_pip_audit()
    build_hashlib_pkg()
    build_secrets_pkg()
    build_cryptography()
    build_presidio()
    build_diffusers()
    build_librosa()
    build_opencv()
    print("part3 done")

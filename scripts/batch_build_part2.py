#!/usr/bin/env python3
"""Part 2: infra-ops, automation, security-gov, ai-ml-engineering galleries."""
from __future__ import annotations

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("batch1", HERE / "batch_build_ops_security_aiml.py")
b1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1)
case_json = b1.case_json
write_pkg = b1.write_pkg
tax = b1.tax
ASOF = b1.ASOF


def build_psutil():
    pkgs = ["psutil"]
    refs = {
        "psutil-docs": {"title": "psutil", "url": "https://psutil.readthedocs.io/"},
        "psutil-proc": {"title": "Process", "url": "https://psutil.readthedocs.io/en/latest/#processes"},
    }
    taxonomy = tax([
        {"id": "cpu", "name": "CPU", "description": "利用率与计数。", "color": "mint", "kind": "outcome",
         "groups": [["usage", "利用率"]]},
        {"id": "mem", "name": "内存", "description": "virtual_memory。", "color": "amber", "kind": "outcome",
         "groups": [["virt", "虚拟内存"]]},
        {"id": "disk", "name": "磁盘", "description": "disk_usage / io。", "color": "blue", "kind": "outcome",
         "groups": [["usage", "用量"], ["io", "IO"]]},
        {"id": "net", "name": "网络", "description": "net_io_counters。", "color": "rose", "kind": "outcome",
         "groups": [["io", "计数"]]},
        {"id": "proc", "name": "进程", "description": "Process / pid。", "color": "slate", "kind": "outcome",
         "groups": [["list", "列表"], ["self", "当前"]]},
        {"id": "sys", "name": "系统", "description": "boot_time 等。", "color": "mint", "kind": "common",
         "groups": [["boot", "启动"]]},
    ])
    note = "本机实跑"
    cases = [
        (case_json(id="cpu-percent-sample", domain="cpu", group="usage", level="basic", title="cpu_percent 采样",
                   goal="interval=0.1 采样 CPU%。", summary="打印 float。", sample="cpu_percent=...",
                   packages=pkgs, explain=[("cpu_percent", "interval>0 阻塞采样。")],
                   modify=[("单核", "percpu=True")], limits="虚拟机数值可能抖动。",
                   refs=["psutil-docs"], tags=["cpu"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil
    v = psutil.cpu_percent(interval=0.1)
    print("cpu_percent=", v)
    assert isinstance(v, float)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="virtual-memory-snapshot", domain="mem", group="virt", level="basic", title="virtual_memory 快照",
                   goal="打印 total/available/percent。", summary="字段齐全。", sample="percent=...",
                   packages=pkgs, explain=[("virtual_memory", "命名元组。")],
                   modify=[("swap", "psutil.swap_memory()")], limits="容器内 total 可能受限。",
                   refs=["psutil-docs"], tags=["memory"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil
    m = psutil.virtual_memory()
    print("total=", m.total, "available=", m.available, "percent=", m.percent)
    assert m.total > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="disk-usage-root", domain="disk", group="usage", level="basic", title="disk_usage 根路径",
                   goal="统计 / 或当前盘用量。", summary="total>0。", sample="disk_usage=...",
                   packages=pkgs, explain=[("disk_usage", "路径所在挂载点。")],
                   modify=[("路径", "换家目录")], limits="无权限挂载点会报错。",
                   refs=["psutil-docs"], tags=["disk"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil, os
    path = "/" if os.name != "nt" else "C:\\\\"
    u = psutil.disk_usage(path)
    print("path=", path, "total=", u.total, "used=", u.used, "percent=", u.percent)
    assert u.total > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="disk-io-counters", domain="disk", group="io", level="basic", title="disk_io_counters",
                   goal="读读写字节计数。", summary="有 read_bytes 或 SKIP。", sample="read_bytes=...",
                   packages=pkgs, explain=[("disk_io_counters", "部分平台返回 None。")],
                   modify=[("perdisk", "perdisk=True")], limits="沙箱可能无权限。",
                   refs=["psutil-docs"], tags=["io"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil
    c = psutil.disk_io_counters()
    if c is None:
        print("SKIP: disk_io_counters unavailable")
        return 0
    print("read_bytes=", c.read_bytes, "write_bytes=", c.write_bytes)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="net-io-counters", domain="net", group="io", level="basic", title="net_io_counters",
                   goal="打印 bytes_sent/recv。", summary="计数可读。", sample="bytes_sent=...",
                   packages=pkgs, explain=[("net_io_counters", "累计值。")],
                   modify=[("pernic", "pernic=True")], limits="虚拟网卡噪声大。",
                   refs=["psutil-docs"], tags=["net"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil
    c = psutil.net_io_counters()
    print("bytes_sent=", c.bytes_sent, "bytes_recv=", c.bytes_recv)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="process-iter-top", domain="proc", group="list", level="intermediate", title="process_iter 取前几进程",
                   goal="列出最多 5 个 pid+name。", summary="可迭代。", sample="pid=...",
                   packages=pkgs, explain=[("process_iter", "attrs 减少调用。")],
                   modify=[("过滤", "按 name 过滤")], limits="无权限进程会 AccessDenied。",
                   refs=["psutil-proc"], tags=["process"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil
    n = 0
    for p in psutil.process_iter(attrs=["pid", "name"]):
        print("pid=", p.info["pid"], "name=", p.info.get("name"))
        n += 1
        if n >= 5:
            break
    assert n > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="process-self-rss", domain="proc", group="self", level="basic", title="当前进程 memory_info",
                   goal="打印自身 RSS。", summary="rss>0。", sample="rss=...",
                   packages=pkgs, explain=[("Process", "默认当前进程。")],
                   modify=[("cpu_times", "p.cpu_times()")], limits="RSS 定义因 OS 而异。",
                   refs=["psutil-proc"], tags=["rss"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil
    p = psutil.Process()
    mi = p.memory_info()
    print("pid=", p.pid, "rss=", mi.rss, "vms=", mi.vms)
    assert mi.rss > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="boot-time-epoch", domain="sys", group="boot", level="basic", title="boot_time 开机时间",
                   goal="打印 epoch 与可读时间。", summary="boot_time>0。", sample="boot_time=...",
                   packages=pkgs, explain=[("boot_time", "返回 epoch 秒。")],
                   modify=[("格式化", "datetime.fromtimestamp")], limits="容器可能是宿主机时间。",
                   refs=["psutil-docs"], tags=["boot"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import psutil, datetime
    bt = psutil.boot_time()
    print("boot_time=", bt, "iso=", datetime.datetime.fromtimestamp(bt).isoformat())
    assert bt > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("infra-ops/psutil", title="psutil Gallery", package="psutil",
              desc="系统与进程监控：CPU/内存/磁盘/网络/Process。", port=4547,
              requirements="psutil>=5.9", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"psutil": ">=5.9"}, "notes": ""},
              cases=cases, tasks_md="# psutil\n\nCPU/内存/磁盘/网络/进程/boot_time\n",
              sources_md="# 来源\n\nhttps://psutil.readthedocs.io/\n", mode="local_preferred")


def build_dnspython():
    pkgs = ["dnspython"]
    refs = {
        "dns-docs": {"title": "dnspython", "url": "https://dnspython.readthedocs.io/"},
        "dns-resolver": {"title": "Resolver", "url": "https://dnspython.readthedocs.io/en/stable/resolver-class.html"},
    }
    taxonomy = tax([
        {"id": "query", "name": "查询", "description": "A/MX/TXT。", "color": "mint", "kind": "outcome",
         "groups": [["a", "A"], ["mx", "MX"], ["txt", "TXT"]]},
        {"id": "name", "name": "名称", "description": "dns.name。", "color": "amber", "kind": "outcome",
         "groups": [["parse", "解析"]]},
        {"id": "msg", "name": "报文", "description": "make_query。", "color": "blue", "kind": "outcome",
         "groups": [["build", "构造"]]},
        {"id": "cfg", "name": "配置", "description": "Resolver 超时等。", "color": "rose", "kind": "outcome",
         "groups": [["resolver", "Resolver"]]},
        {"id": "rev", "name": "反向", "description": "PTR。", "color": "slate", "kind": "outcome",
         "groups": [["ptr", "PTR"]]},
    ])
    note = "本机实跑（需网络 DNS；失败则 SKIP）"
    cases = [
        (case_json(id="resolve-a-record", domain="query", group="a", level="basic", title="解析 example.com A 记录",
                   goal="dns.resolver.resolve A。", summary="有地址或 SKIP。", sample="A=...",
                   packages=pkgs, explain=[("resolve", "返回 Answer。")], modify=[("域名", "换目标")],
                   limits="需出网。", refs=["dns-resolver"], tags=["A"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import dns.resolver
    try:
        ans = dns.resolver.resolve("example.com", "A")
        for r in ans:
            print("A=", r.to_text())
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="resolve-mx-record", domain="query", group="mx", level="basic", title="解析 MX",
                   goal="example.com MX。", summary="MX 或 SKIP。", sample="MX=...",
                   packages=pkgs, explain=[("MX", "preference + exchange。")], modify=[("域名", "换邮箱域")],
                   limits="需出网。", refs=["dns-resolver"], tags=["MX"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import dns.resolver
    try:
        ans = dns.resolver.resolve("example.com", "MX")
        for r in ans:
            print("MX=", r.preference, r.exchange)
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="resolve-txt-record", domain="query", group="txt", level="basic", title="解析 TXT",
                   goal="example.com TXT。", summary="TXT 或 SKIP。", sample="TXT=...",
                   packages=pkgs, explain=[("TXT", "可能多字符串。")], modify=[("类型", "试 SPF 域")],
                   limits="需出网。", refs=["dns-resolver"], tags=["TXT"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import dns.resolver
    try:
        ans = dns.resolver.resolve("example.com", "TXT")
        for r in ans:
            print("TXT=", r.to_text()[:120])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="dns-name-parse", domain="name", group="parse", level="basic", title="dns.name.from_text",
                   goal="解析名称并看 labels。", summary="labels 可打印。", sample="labels=...",
                   packages=pkgs, explain=[("from_text", "不需网络。")], modify=[("相对名", "origin 参数")],
                   limits="非法标签抛异常。", refs=["dns-docs"], tags=["name"], vstatus="local", vnote="本机实跑（无网络）"),
         '''#!/usr/bin/env python3
def main():
    import dns.name
    n = dns.name.from_text("www.example.com")
    print("name=", n, "labels=", list(n.labels))
    assert n.labels
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="make-query-message", domain="msg", group="build", level="basic", title="make_query 构造报文",
                   goal="构造 A 查询并 to_text。", summary="报文含 QUESTION。", sample="QUESTION...",
                   packages=pkgs, explain=[("make_query", "离线构造。")], modify=[("类型", "AAAA")],
                   limits="未发送。", refs=["dns-docs"], tags=["message"], vstatus="local", vnote="本机实跑（无网络）"),
         '''#!/usr/bin/env python3
def main():
    import dns.message
    import dns.rdatatype
    q = dns.message.make_query("example.com", dns.rdatatype.A)
    text = q.to_text()
    print(text)
    assert "QUESTION" in text or "example.com" in text
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="resolver-timeout-config", domain="cfg", group="resolver", level="intermediate", title="自定义 Resolver 超时",
                   goal="lifetime/timeout 配置后查询。", summary="配置生效或 SKIP。", sample="timeout=...",
                   packages=pkgs, explain=[("Resolver", "可设 nameservers。")], modify=[("nameservers", "8.8.8.8")],
                   limits="网络失败则 SKIP。", refs=["dns-resolver"], tags=["timeout"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import dns.resolver
    r = dns.resolver.Resolver(configure=True)
    r.lifetime = 3.0
    r.timeout = 2.0
    print("timeout=", r.timeout, "lifetime=", r.lifetime)
    try:
        ans = r.resolve("example.com", "A")
        print("n=", len(ans))
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="reverse-ptr-lookup", domain="rev", group="ptr", level="intermediate", title="反向 PTR 查询",
                   goal="对 8.8.8.8 做 PTR（可 SKIP）。", summary="PTR 或 SKIP。", sample="PTR=...",
                   packages=pkgs, explain=[("resolve_address", "便捷反向。")], modify=[("IP", "换地址")],
                   limits="需出网且有 PTR。", refs=["dns-resolver"], tags=["PTR"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    import dns.resolver
    try:
        ans = dns.resolver.resolve_address("8.8.8.8")
        for r in ans:
            print("PTR=", r.to_text())
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="rdatatype-from-text", domain="msg", group="build", level="basic", title="rdatatype.from_text",
                   goal="把 'A'/'MX' 转枚举值。", summary="数值正确。", sample="A=1",
                   packages=pkgs, explain=[("rdatatype", "类型常量。")], modify=[("类型", "试 CNAME")],
                   limits="未知类型抛错。", refs=["dns-docs"], tags=["rdatatype"], vstatus="local", vnote="本机实跑"),
         '''#!/usr/bin/env python3
def main():
    import dns.rdatatype
    for name in ("A", "MX", "TXT"):
        print(name, "=", int(dns.rdatatype.from_text(name)))
    assert int(dns.rdatatype.from_text("A")) == 1
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("infra-ops/dnspython", title="dnspython Gallery", package="dnspython",
              desc="DNS 查询与报文构造。", port=4548, requirements="dnspython>=2.4",
              taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"dnspython": ">=2.4"}, "notes": "部分案例需 DNS"},
              cases=cases, tasks_md="# dnspython\n\nA/MX/TXT/PTR、name、make_query、Resolver\n",
              sources_md="# 来源\n\nhttps://dnspython.readthedocs.io/\n", mode="local_preferred")


def build_socket():
    pkgs = []
    refs = {
        "py-socket": {"title": "socket", "url": "https://docs.python.org/3/library/socket.html"},
    }
    taxonomy = tax([
        {"id": "tcp", "name": "TCP", "description": "本地回环。", "color": "mint", "kind": "outcome",
         "groups": [["echo", "回显"], ["timeout", "超时"]]},
        {"id": "udp", "name": "UDP", "description": "数据报。", "color": "amber", "kind": "outcome",
         "groups": [["echo", "回显"]]},
        {"id": "addr", "name": "地址", "description": "getaddrinfo。", "color": "blue", "kind": "outcome",
         "groups": [["gai", "解析"]]},
        {"id": "opts", "name": "选项", "description": "SO_REUSEADDR 等。", "color": "rose", "kind": "outcome",
         "groups": [["reuse", "复用"], ["bind", "绑定"]]},
        {"id": "unix", "name": "UNIX", "description": "AF_UNIX。", "color": "slate", "kind": "outcome",
         "groups": [["stream", "流"]]},
    ])
    note = "本机实跑"
    cases = [
        (case_json(id="tcp-echo-localhost", domain="tcp", group="echo", level="basic", title="TCP 本地回显",
                   goal="线程服务器 echo 客户端消息。", summary="收到 PONG。", sample="PONG",
                   packages=pkgs, explain=[("bind/listen/accept", "标准阻塞套接字。")],
                   modify=[("端口", "0 表示临时端口")], limits="仅演示 localhost。",
                   refs=["py-socket"], tags=["tcp"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import socket, threading
def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    host, port = srv.getsockname()
    srv.listen(1)
    def serve():
        conn, _ = srv.accept()
        with conn:
            data = conn.recv(1024)
            conn.sendall(b"PONG:" + data)
    t = threading.Thread(target=serve, daemon=True)
    t.start()
    with socket.create_connection((host, port), timeout=2) as c:
        c.sendall(b"ping")
        print(c.recv(1024).decode())
    srv.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="udp-echo-localhost", domain="udp", group="echo", level="basic", title="UDP 本地回显",
                   goal="UDP server/client 交换。", summary="收到数据。", sample="udp-ok",
                   packages=pkgs, explain=[("SOCK_DGRAM", "无连接。")],
                   modify=[("载荷", "改 bytes")], limits="丢包本例忽略。",
                   refs=["py-socket"], tags=["udp"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import socket, threading
def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind(("127.0.0.1", 0))
    host, port = srv.getsockname()
    def serve():
        data, addr = srv.recvfrom(1024)
        srv.sendto(b"udp-ok:" + data, addr)
    threading.Thread(target=serve, daemon=True).start()
    cli = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cli.settimeout(2)
    cli.sendto(b"hi", (host, port))
    print(cli.recvfrom(1024)[0])
    cli.close(); srv.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="getaddrinfo-localhost", domain="addr", group="gai", level="basic", title="getaddrinfo 解析 localhost",
                   goal="列出 family/sockaddr。", summary="至少一条。", sample="sockaddr=...",
                   packages=pkgs, explain=[("getaddrinfo", "协议无关解析。")],
                   modify=[("类型", "SOCK_STREAM")], limits="结果依系统。",
                   refs=["py-socket"], tags=["getaddrinfo"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import socket
def main():
    infos = socket.getaddrinfo("localhost", 80, type=socket.SOCK_STREAM)
    for fam, typ, proto, canon, sockaddr in infos[:5]:
        print("family=", fam, "sockaddr=", sockaddr)
    assert infos
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="socket-settimeout", domain="tcp", group="timeout", level="basic", title="settimeout 超时",
                   goal="对未监听端口短超时 connect 期望超时。", summary="timeout 触发。", sample="timed out",
                   packages=pkgs, explain=[("settimeout", "阻塞操作时限。")],
                   modify=[("秒数", "改 timeout")], limits="选一高位端口。",
                   refs=["py-socket"], tags=["timeout"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import socket
def main():
    s = socket.socket()
    s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", 1))  # usually closed
        print("unexpected connect")
    except (TimeoutError, socket.timeout, ConnectionRefusedError, OSError) as e:
        print("expected:", type(e).__name__, e)
    finally:
        s.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="bind-ephemeral-port", domain="opts", group="bind", level="basic", title="绑定临时端口",
                   goal="bind(...,0) 后 getsockname。", summary="port>0。", sample="port=...",
                   packages=pkgs, explain=[("port 0", "内核分配。")],
                   modify=[("双栈", "AF_INET6")], limits="权限不足时失败。",
                   refs=["py-socket"], tags=["bind"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import socket
def main():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    host, port = s.getsockname()
    print("bound=", host, port)
    assert port > 0
    s.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="so-reuseaddr-option", domain="opts", group="reuse", level="basic", title="SO_REUSEADDR",
                   goal="设置并读回复用选项。", summary="值为 1。", sample="SO_REUSEADDR=1",
                   packages=pkgs, explain=[("setsockopt", "SOL_SOCKET 级。")],
                   modify=[("其它选项", "SO_KEEPALIVE")], limits="Windows 语义略不同。",
                   refs=["py-socket"], tags=["reuse"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import socket
def main():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    v = s.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR)
    print("SO_REUSEADDR=", v)
    s.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="create-connection-http-head", domain="tcp", group="echo", level="intermediate",
                   title="create_connection 发 HTTP HEAD（可 SKIP）",
                   goal="连 example.com:80 发 HEAD。", summary="有响应或 SKIP。", sample="HTTP/...",
                   packages=pkgs, explain=[("create_connection", "封装 getaddrinfo+connect。")],
                   modify=[("HTTPS", "用 ssl.wrap")], limits="需出网。",
                   refs=["py-socket"], tags=["http"], vstatus="local", vnote="网络可选"),
         '''#!/usr/bin/env python3
import socket
def main():
    try:
        with socket.create_connection(("example.com", 80), timeout=3) as s:
            s.sendall(b"HEAD / HTTP/1.1\\r\\nHost: example.com\\r\\nConnection: close\\r\\n\\r\\n")
            data = s.recv(200)
            print(data.decode(errors="replace").splitlines()[0])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="af-unix-stream", domain="unix", group="stream", level="intermediate", title="AF_UNIX 流套接字",
                   goal="临时路径上 UNIX 回显；不支持则 SKIP。", summary="UNIX 或 SKIP。", sample="unix-ok",
                   packages=pkgs, explain=[("AF_UNIX", "本机 IPC。")],
                   modify=[("路径", "换 socket 文件")], limits="Windows 旧版不支持。",
                   refs=["py-socket"], tags=["unix"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import socket, os, tempfile, threading
from pathlib import Path
def main():
    if not hasattr(socket, "AF_UNIX"):
        print("SKIP: AF_UNIX unsupported")
        return 0
    path = Path(tempfile.mkdtemp()) / "s.sock"
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(str(path))
    srv.listen(1)
    def serve():
        c, _ = srv.accept()
        with c:
            c.sendall(b"unix-ok")
    threading.Thread(target=serve, daemon=True).start()
    cli = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    cli.connect(str(path))
    print(cli.recv(64))
    cli.close(); srv.close()
    try: path.unlink()
    except OSError: pass
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("infra-ops/socket", title="socket Gallery", package="socket",
              desc="标准库 socket：TCP/UDP/UNIX 与地址解析。", port=4549, requirements="# stdlib only",
              taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {}, "notes": "stdlib"},
              cases=cases, tasks_md="# socket\n\nTCP/UDP/timeout/getaddrinfo/AF_UNIX\n",
              sources_md="# 来源\n\nhttps://docs.python.org/3/library/socket.html\n", mode="local_preferred")


def build_zipfile():
    pkgs = []
    refs = {"py-zipfile": {"title": "zipfile", "url": "https://docs.python.org/3/library/zipfile.html"}}
    taxonomy = tax([
        {"id": "write", "name": "写入", "description": "创建压缩包。", "color": "mint", "kind": "outcome",
         "groups": [["create", "创建"], ["writestr", "写字符串"]]},
        {"id": "read", "name": "读取", "description": "列表与提取。", "color": "amber", "kind": "outcome",
         "groups": [["list", "列表"], ["extract", "提取"]]},
        {"id": "meta", "name": "元数据", "description": "ZipInfo / testzip。", "color": "blue", "kind": "outcome",
         "groups": [["info", "ZipInfo"], ["test", "校验"]]},
        {"id": "compress", "name": "压缩", "description": "ZIP_DEFLATED。", "color": "rose", "kind": "outcome",
         "groups": [["deflate", "Deflate"]]},
    ])
    note = "本机实跑"
    preamble = '''
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures"
FIX.mkdir(parents=True, exist_ok=True)
'''
    cases = [
        (case_json(id="create-zip-from-files", domain="write", group="create", level="basic", title="创建含两文件的 zip",
                   goal="write 两个文本文件进 zip。", summary="namelist 长度 2。", sample="a.txt,b.txt",
                   packages=pkgs, explain=[("ZipFile.write", "按路径写入。")],
                   modify=[("arcname", "自定义包内路径")], limits="注意路径穿越。",
                   refs=["py-zipfile"], tags=["create"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    a, b = FIX / "a.txt", FIX / "b.txt"
    a.write_text("A", encoding="utf-8"); b.write_text("B", encoding="utf-8")
    zpath = FIX / "two.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.write(a, arcname="a.txt"); zf.write(b, arcname="b.txt")
    with zipfile.ZipFile(zpath) as zf:
        print(zf.namelist())
        assert set(zf.namelist()) == {{"a.txt", "b.txt"}}
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="writestr-in-memory", domain="write", group="writestr", level="basic", title="writestr 写入字符串",
                   goal="不经临时文件写入成员。", summary="读回内容。", sample="hello",
                   packages=pkgs, explain=[("writestr", "直接写 bytes/str。")],
                   modify=[("压缩", "compress_type")], limits="大文件仍建议 write。",
                   refs=["py-zipfile"], tags=["writestr"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    zpath = FIX / "mem.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("note.txt", "hello")
    with zipfile.ZipFile(zpath) as zf:
        print(zf.read("note.txt"))
        assert zf.read("note.txt") == b"hello"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="namelist-and-infodict", domain="read", group="list", level="basic", title="namelist 与 infolist",
                   goal="打印成员与文件大小。", summary="infolist 非空。", sample="file_size=...",
                   packages=pkgs, explain=[("infolist", "ZipInfo 列表。")],
                   modify=[("过滤", "按后缀筛")], limits="目录项可能以 / 结尾。",
                   refs=["py-zipfile"], tags=["list"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    zpath = FIX / "list.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("x.bin", b"12345")
    with zipfile.ZipFile(zpath) as zf:
        print("names=", zf.namelist())
        for info in zf.infolist():
            print("name=", info.filename, "file_size=", info.file_size)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="extract-one-member", domain="read", group="extract", level="basic", title="extract 单个成员",
                   goal="解压到 fixtures/extract_out。", summary="文件存在。", sample="out/hi.txt",
                   packages=pkgs, explain=[("extract", "可指定路径。")],
                   modify=[("extractall", "解压全部")], limits="校验目标在目录内。",
                   refs=["py-zipfile"], tags=["extract"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    zpath = FIX / "one.zip"
    out = FIX / "extract_out"
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("hi.txt", "hi")
    with zipfile.ZipFile(zpath) as zf:
        zf.extract("hi.txt", path=out)
    text = (out / "hi.txt").read_text(encoding="utf-8")
    print(text)
    assert text == "hi"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="zipinfo-datetime", domain="meta", group="info", level="basic", title="ZipInfo 日期时间",
                   goal="设置 date_time 并读回。", summary="元组匹配。", sample="date_time=...",
                   packages=pkgs, explain=[("ZipInfo", "可手工构造。")],
                   modify=[("external_attr", "权限位")], limits="ZIP 时间精度到秒。",
                   refs=["py-zipfile"], tags=["ZipInfo"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    zpath = FIX / "info.zip"
    info = zipfile.ZipInfo("t.txt", date_time=(2026, 12, 15, 12, 0, 0))
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr(info, "x")
    with zipfile.ZipFile(zpath) as zf:
        i = zf.getinfo("t.txt")
        print("date_time=", i.date_time)
        assert i.date_time[0] == 2026
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="testzip-integrity", domain="meta", group="test", level="basic", title="testzip 完整性",
                   goal="正常包 testzip 返回 None。", summary="None 表示通过。", sample="testzip=None",
                   packages=pkgs, explain=[("testzip", "CRC 检查。")],
                   modify=[("损坏包", "截断文件再测")], limits="不能替代杀毒。",
                   refs=["py-zipfile"], tags=["testzip"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    zpath = FIX / "ok.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("a", "data")
    with zipfile.ZipFile(zpath) as zf:
        bad = zf.testzip()
        print("testzip=", bad)
        assert bad is None
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="deflated-compression", domain="compress", group="deflate", level="basic", title="ZIP_DEFLATED 压缩",
                   goal="压缩前后大小对比。", summary="compress_size 更小。", sample="compress_type=8",
                   packages=pkgs, explain=[("ZIP_DEFLATED", "需 zlib。")],
                   modify=[("级别", "compresslevel")], limits="极小文件可能不划算。",
                   refs=["py-zipfile"], tags=["deflate"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    zpath = FIX / "def.zip"
    payload = ("hello-world-" * 200).encode()
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("big.txt", payload)
    with zipfile.ZipFile(zpath) as zf:
        i = zf.getinfo("big.txt")
        print("file_size=", i.file_size, "compress_size=", i.compress_size, "type=", i.compress_type)
        assert i.compress_type == zipfile.ZIP_DEFLATED
        assert i.compress_size < i.file_size
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="append-mode-zip", domain="write", group="create", level="intermediate", title="模式 a 追加成员",
                   goal="已有 zip 再追加文件。", summary="两个成员。", sample="namelist=2",
                   packages=pkgs, explain=[("mode='a'", "追加。")],
                   modify=[("覆盖", "同名行为依实现")], limits="损坏包勿追加。",
                   refs=["py-zipfile"], tags=["append"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{preamble}
import zipfile
def main():
    zpath = FIX / "app.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("one.txt", "1")
    with zipfile.ZipFile(zpath, "a") as zf:
        zf.writestr("two.txt", "2")
    with zipfile.ZipFile(zpath) as zf:
        print(zf.namelist())
        assert zf.namelist() == ["one.txt", "two.txt"]
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("infra-ops/zipfile", title="zipfile Gallery", package="zipfile",
              desc="标准库 zipfile：创建、读取、压缩与校验。", port=4550, requirements="# stdlib only",
              taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {}, "notes": "stdlib"},
              cases=cases, tasks_md="# zipfile\n\n创建/读取/ZipInfo/testzip/DEFLATE/追加\n",
              sources_md="# 来源\n\nhttps://docs.python.org/3/library/zipfile.html\n", mode="local_preferred")


if __name__ == "__main__":
    build_psutil()
    build_dnspython()
    build_socket()
    build_zipfile()
    print("part2a done")

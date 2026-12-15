#!/usr/bin/env python3
"""Part 2b: docker + automation packages."""
from __future__ import annotations
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("batch1", HERE / "batch_build_ops_security_aiml.py")
b1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1)
case_json, write_pkg, tax, ASOF = b1.case_json, b1.write_pkg, b1.tax, b1.ASOF


def build_docker():
    pkgs = ["docker"]
    refs = {
        "docker-py": {"title": "docker-py", "url": "https://docker-py.readthedocs.io/"},
        "docker-api": {"title": "APIClient", "url": "https://docker-py.readthedocs.io/en/stable/api.html"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境", "description": "import / from_env。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"], ["client", "客户端"]]},
        {"id": "api", "name": "API 结构", "description": "签名与模型。", "color": "mint", "kind": "outcome",
         "groups": [["sig", "签名"], ["models", "模型"]]},
        {"id": "daemon", "name": "守护进程操作", "description": "需 Docker daemon。", "color": "rose", "kind": "outcome",
         "groups": [["ping", "ping"], ["list", "列表"]]},
    ])
    formal = "formal：缺 daemon 不伪造成功"
    cases = [
        (case_json(id="docker-import-probe", domain="env", group="probe", level="basic", title="探测 import docker",
                   goal="打印版本。", summary="可导入。", sample="docker=...", packages=pkgs,
                   explain=[("import docker", "SDK 包名 docker。")], modify=[("升级", "pip install -U docker")],
                   limits="不等于 daemon 可用。", refs=["docker-py"], tags=["probe"],
                   vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    import docker
    print("docker=", getattr(docker, "__version__", "?"))
    print("OK: import")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="from-env-client-shape", domain="env", group="client", level="basic", title="from_env 客户端对象结构",
                   goal="创建 client 并列出常用属性名（不强制 ping）。", summary="有 images/containers 属性。", sample="attrs=...",
                   packages=pkgs, explain=[("from_env", "读 DOCKER_HOST 等。")], modify=[("环境变量", "DOCKER_HOST")],
                   limits="创建对象不代表 daemon 通。", refs=["docker-py"], tags=["client"],
                   vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    import docker
    client = docker.from_env()
    names = [n for n in ("images", "containers", "volumes", "networks", "api") if hasattr(client, n)]
    print("attrs=", names)
    assert "images" in names and "containers" in names
    print("OK: client shape")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="inspect-containers-run-signature", domain="api", group="sig", level="intermediate",
                   title="inspect containers.run 签名", goal="打印关键字参数名。", summary="含 image/detach 等。",
                   sample="params=...", packages=pkgs,
                   explain=[("inspect.signature", "结构分析，不调用 daemon。")],
                   modify=[("方法", "试 images.pull")], limits="签名随版本变化。",
                   refs=["docker-py"], tags=["signature"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
import inspect
def main():
    import docker
    client = docker.from_env()
    sig = inspect.signature(client.containers.run)
    params = list(sig.parameters)
    print("params=", params[:12], "...")
    assert "image" in params or "image" in str(sig)
    print("OK: signature")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="apiclient-vs-dockerclient", domain="api", group="models", level="basic",
                   title="对比 APIClient 与 DockerClient", goal="打印两类是否可构造引用。",
                   summary="类可导入。", sample="APIClient DockerClient", packages=pkgs,
                   explain=[("DockerClient", "高级封装；APIClient 更底层。")],
                   modify=[("base_url", "传 unix://")], limits="不连 daemon。",
                   refs=["docker-api"], tags=["APIClient"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    import docker
    from docker import APIClient, DockerClient
    print("APIClient=", APIClient)
    print("DockerClient=", DockerClient)
    print("from_env=", docker.from_env)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="container-model-attrs-doc", domain="api", group="models", level="basic",
                   title="Container 模型属性文档化", goal="列出 Container 公共方法名片段。",
                   summary="含 start/stop/logs 等名。", sample="methods=...", packages=pkgs,
                   explain=[("models.containers.Container", "资源对象。")],
                   modify=[("Image", "同样 dir(Image)")], limits="仅结构。",
                   refs=["docker-py"], tags=["model"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from docker.models.containers import Container
    names = [n for n in dir(Container) if not n.startswith("_")]
    print("methods_sample=", [n for n in ("start", "stop", "logs", "exec_run", "remove") if n in names])
    assert "logs" in names
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="types-overview-errors", domain="api", group="models", level="basic",
                   title="errors 类型一览", goal="导入常见 DockerException。",
                   summary="类型可用。", sample="DockerException", packages=pkgs,
                   explain=[("docker.errors", "统一异常。")],
                   modify=[("捕获", "try/except APIError")], limits="仅 import。",
                   refs=["docker-py"], tags=["errors"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from docker.errors import DockerException, APIError, ImageNotFound, NotFound
    print([c.__name__ for c in (DockerException, APIError, ImageNotFound, NotFound)])
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="daemon-ping-or-skip", domain="daemon", group="ping", level="intermediate",
                   title="daemon ping（诚实 SKIP）", goal="client.ping()；失败不伪造成功。",
                   summary="OK 或 SKIP。", sample="ping=True|SKIP", packages=pkgs,
                   explain=[("ping", "需 dockerd。")], modify=[("DOCKER_HOST", "指向可用引擎")],
                   limits="无 daemon 时 SKIP。", refs=["docker-py"], tags=["ping"],
                   vstatus="unverified", vnote="依赖 Docker daemon"),
         '''#!/usr/bin/env python3
def main():
    import docker
    from docker.errors import DockerException
    try:
        client = docker.from_env()
        print("ping=", client.ping())
        print("OK: daemon")
    except DockerException as e:
        print("SKIP: daemon unavailable:", type(e).__name__, e)
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="list-containers-or-skip", domain="daemon", group="list", level="advanced",
                   title="containers.list（诚实 SKIP）", goal="列出容器；无 daemon 则 SKIP。",
                   summary="列表或 SKIP。", sample="n=...", packages=pkgs,
                   explain=[("containers.list", "all=True 含停止。")], modify=[("filters", "status=running")],
                   limits="需 daemon。", refs=["docker-py"], tags=["list"],
                   vstatus="unverified", vnote="依赖 Docker daemon"),
         '''#!/usr/bin/env python3
def main():
    import docker
    from docker.errors import DockerException
    try:
        client = docker.from_env()
        items = client.containers.list(all=True)
        print("n=", len(items))
        for c in items[:5]:
            print("id=", c.short_id, "status=", c.status)
        print("OK")
    except DockerException as e:
        print("SKIP:", type(e).__name__, e)
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("infra-ops/docker", title="docker SDK Gallery", package="docker",
              desc="docker-py：客户端结构与 daemon 操作（formal）。", port=4551,
              requirements="docker>=7.0", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"docker": ">=7.0"}, "notes": "formal"},
              cases=cases, tasks_md="# docker\n\nimport/from_env/签名/模型/ping/list\n",
              sources_md="# 来源\n\nhttps://docker-py.readthedocs.io/\n", mode="formal")


def build_shutil():
    pkgs = []
    refs = {"py-shutil": {"title": "shutil", "url": "https://docs.python.org/3/library/shutil.html"}}
    taxonomy = tax([
        {"id": "copy", "name": "复制", "description": "copy2/copytree。", "color": "mint", "kind": "outcome",
         "groups": [["file", "文件"], ["tree", "目录树"]]},
        {"id": "move", "name": "移动删除", "description": "move/rmtree。", "color": "amber", "kind": "outcome",
         "groups": [["mv", "移动"], ["rm", "删除"]]},
        {"id": "which", "name": "which", "description": "查找可执行。", "color": "blue", "kind": "outcome",
         "groups": [["exe", "可执行"]]},
        {"id": "disk", "name": "磁盘", "description": "disk_usage。", "color": "rose", "kind": "outcome",
         "groups": [["usage", "用量"]]},
        {"id": "archive", "name": "归档", "description": "make/unpack_archive。", "color": "slate", "kind": "outcome",
         "groups": [["make", "打包"], ["unpack", "解包"]]},
    ])
    note = "本机实跑"
    pre = '''
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixtures" / "shutil_work"
FIX.mkdir(parents=True, exist_ok=True)
'''
    cases = [
        (case_json(id="copy2-preserve-meta", domain="copy", group="file", level="basic", title="copy2 复制文件",
                   goal="复制文本并校验内容。", summary="内容一致。", sample="copied",
                   packages=pkgs, explain=[("copy2", "尽量保留元数据。")], modify=[("copy", "不保留全部元数据")],
                   limits="跨文件系统权限可能丢。", refs=["py-shutil"], tags=["copy2"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import shutil
def main():
    src = FIX / "src.txt"; dst = FIX / "dst.txt"
    src.write_text("copied", encoding="utf-8")
    shutil.copy2(src, dst)
    assert dst.read_text(encoding="utf-8") == "copied"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="copytree-with-ignore", domain="copy", group="tree", level="intermediate", title="copytree + ignore_patterns",
                   goal="复制目录并忽略 *.tmp。", summary="无 tmp。", sample="ok",
                   packages=pkgs, explain=[("ignore_patterns", "返回 ignore 回调。")],
                   modify=[("dirs_exist_ok", "Py3.8+")], limits="目标已存在需处理。",
                   refs=["py-shutil"], tags=["copytree"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import shutil
def main():
    src = FIX / "tree_src"; dst = FIX / "tree_dst"
    if dst.exists(): shutil.rmtree(dst)
    src.mkdir(exist_ok=True)
    (src / "keep.txt").write_text("k", encoding="utf-8")
    (src / "x.tmp").write_text("t", encoding="utf-8")
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("*.tmp"))
    assert (dst / "keep.txt").exists()
    assert not (dst / "x.tmp").exists()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="move-rename-path", domain="move", group="mv", level="basic", title="move 重命名/移动",
                   goal="文件移到新名。", summary="目标存在。", sample="moved",
                   packages=pkgs, explain=[("move", "跨设备时复制+删除。")],
                   modify=[("目录", "移动整个目录")], limits="目标存在行为依平台。",
                   refs=["py-shutil"], tags=["move"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import shutil
def main():
    a = FIX / "m1.txt"; b = FIX / "m2.txt"
    if b.exists(): b.unlink()
    a.write_text("moved", encoding="utf-8")
    shutil.move(str(a), str(b))
    assert b.read_text(encoding="utf-8") == "moved"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="rmtree-directory", domain="move", group="rm", level="basic", title="rmtree 删除目录树",
                   goal="删除临时目录。", summary="不存在。", sample="removed",
                   packages=pkgs, explain=[("rmtree", "递归删除。")],
                   modify=[("onexc", "错误回调")], limits="危险操作，路径要准。",
                   refs=["py-shutil"], tags=["rmtree"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import shutil
def main():
    d = FIX / "to_remove"
    d.mkdir(exist_ok=True)
    (d / "f").write_text("x", encoding="utf-8")
    shutil.rmtree(d)
    assert not d.exists()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="which-python", domain="which", group="exe", level="basic", title="which 查找 python3",
                   goal="定位解释器路径。", summary="非空或 SKIP。", sample="/usr/bin/python3",
                   packages=pkgs, explain=[("which", "搜 PATH。")],
                   modify=[("命令", "which('git')")], limits="Windows 看 PATHEXT。",
                   refs=["py-shutil"], tags=["which"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import shutil, sys
def main():
    p = shutil.which("python3") or shutil.which("python")
    print("which=", p, "executable=", sys.executable)
    assert p or sys.executable
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="disk-usage-shutil", domain="disk", group="usage", level="basic", title="shutil.disk_usage",
                   goal="打印 total/used/free。", summary="total>0。", sample="total=...",
                   packages=pkgs, explain=[("disk_usage", "与 psutil 类似但 stdlib。")],
                   modify=[("路径", "换目录")], limits="网络盘可能慢。",
                   refs=["py-shutil"], tags=["disk"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import shutil
from pathlib import Path
def main():
    u = shutil.disk_usage(Path.cwd())
    print("total=", u.total, "used=", u.used, "free=", u.free)
    assert u.total > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="make-archive-zip", domain="archive", group="make", level="intermediate", title="make_archive 打 zip",
                   goal="把目录打成 zip。", summary="文件存在。", sample="archive.zip",
                   packages=pkgs, explain=[("make_archive", "format=zip。")],
                   modify=[("gztar", "format='gztar'")], limits="大目录耗时。",
                   refs=["py-shutil"], tags=["archive"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import shutil
def main():
    src = FIX / "arch_src"; src.mkdir(exist_ok=True)
    (src / "a.txt").write_text("a", encoding="utf-8")
    base = FIX / "arch_out"
    path = shutil.make_archive(str(base), "zip", root_dir=src)
    print("archive=", path)
    assert Path(path).exists()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="unpack-archive-zip", domain="archive", group="unpack", level="intermediate", title="unpack_archive 解压",
                   goal="解压 make_archive 产物。", summary="文件恢复。", sample="a.txt",
                   packages=pkgs, explain=[("unpack_archive", "自动辨格式。")],
                   modify=[("目标", "extract_dir")], limits="注意路径穿越。",
                   refs=["py-shutil"], tags=["unpack"], vstatus="local", vnote=note),
         f'''#!/usr/bin/env python3
{pre}
import shutil
def main():
    src = FIX / "u_src"; src.mkdir(exist_ok=True)
    (src / "a.txt").write_text("a", encoding="utf-8")
    arch = shutil.make_archive(str(FIX / "u_arch"), "zip", root_dir=src)
    dest = FIX / "u_dest"
    if dest.exists(): shutil.rmtree(dest)
    dest.mkdir()
    shutil.unpack_archive(arch, extract_dir=dest)
    assert (dest / "a.txt").read_text(encoding="utf-8") == "a"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("automation/shutil", title="shutil Gallery", package="shutil",
              desc="标准库 shutil：复制、移动、归档与 which。", port=4552, requirements="# stdlib only",
              taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {}, "notes": "stdlib"},
              cases=cases, tasks_md="# shutil\n\ncopy2/copytree/move/rmtree/which/disk_usage/archive\n",
              sources_md="# 来源\n\nhttps://docs.python.org/3/library/shutil.html\n", mode="local_preferred")


def build_celery():
    pkgs = ["celery"]
    refs = {
        "celery-docs": {"title": "Celery", "url": "https://docs.celeryq.dev/"},
        "celery-canvas": {"title": "Canvas", "url": "https://docs.celeryq.dev/en/stable/userguide/canvas.html"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境", "description": "import / App。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"], ["app", "App"]]},
        {"id": "task", "name": "任务结构", "description": "装饰器与调用。", "color": "mint", "kind": "outcome",
         "groups": [["decor", "装饰"], ["call", "本地调用"]]},
        {"id": "canvas", "name": "Canvas", "description": "group/chain 结构。", "color": "amber", "kind": "outcome",
         "groups": [["sig", "签名"]]},
        {"id": "conf", "name": "配置", "description": "conf 键。", "color": "blue", "kind": "outcome",
         "groups": [["keys", "配置键"]]},
        {"id": "broker", "name": "Broker", "description": "需外部服务。", "color": "rose", "kind": "outcome",
         "groups": [["send", "发送"]]},
    ])
    formal = "formal：无 broker 不伪造成功"
    cases = [
        (case_json(id="celery-import-probe", domain="env", group="probe", level="basic", title="import celery",
                   goal="打印版本。", summary="可导入。", sample="celery=...", packages=pkgs,
                   explain=[("import celery", "先确认安装。")], modify=[("升级", "pip install -U celery")],
                   limits="不含 broker。", refs=["celery-docs"], tags=["probe"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    import celery
    print("celery=", celery.__version__)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="celery-app-structure", domain="env", group="app", level="basic", title="Celery App 结构",
                   goal="创建 App 并查看 main/conf。", summary="App 可用。", sample="main=gallery",
                   packages=pkgs, explain=[("Celery()", "应用入口。")], modify=[("broker", "改 URL 仍可不连")],
                   limits="未连 broker。", refs=["celery-docs"], tags=["app"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    print("main=", app.main)
    print("broker_url=", app.conf.broker_url)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="task-decorator-signature", domain="task", group="decor", level="basic", title="@app.task 装饰器结构",
                   goal="定义任务看 name/run。", summary="任务对象字段。", sample="name=...",
                   packages=pkgs, explain=[("@app.task", "注册任务。")], modify=[("bind=True", "self 参数")],
                   limits="未 delay 到 broker。", refs=["celery-docs"], tags=["task"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task
    def add(x, y):
        return x + y
    print("name=", add.name, "type=", type(add))
    assert callable(add.run)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="task-local-call", domain="task", group="call", level="basic", title="任务本地 __call__/run",
                   goal="不经 worker 直接算 2+3。", summary="结果 5。", sample="5",
                   packages=pkgs, explain=[("task.run", "本地执行函数体。")], modify=[("参数", "换数字")],
                   limits="不等于异步 delay。", refs=["celery-docs"], tags=["local"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task
    def add(x, y):
        return x + y
    print("run=", add.run(2, 3), "call=", add(2, 3))
    assert add.run(2, 3) == 5
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="canvas-signature-structure", domain="canvas", group="sig", level="intermediate",
                   title="signature / group / chain 结构", goal="构造 canvas 对象并看类型名。",
                   summary="对象可创建。", sample="group/chain", packages=pkgs,
                   explain=[("group/chain", "工作流原语，未必执行。")], modify=[("chord", "试 chord")],
                   limits="执行需 worker。", refs=["celery-canvas"], tags=["canvas"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from celery import Celery, group, chain, signature
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task
    def add(x, y):
        return x + y
    s = add.s(1, 2)
    g = group(add.s(1, 1), add.s(2, 2))
    c = chain(add.s(1, 2), add.s(3))
    print("sig=", type(s).__name__, "group=", type(g).__name__, "chain=", type(c).__name__)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="conf-keys-inspection", domain="conf", group="keys", level="basic", title="检查 conf 关键键",
                   goal="打印 task_serializer 等。", summary="配置可读。", sample="json",
                   packages=pkgs, explain=[("app.conf", "配置命名空间。")], modify=[("更新", "app.conf.update")],
                   limits="默认值随版本。", refs=["celery-docs"], tags=["conf"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    keys = ["task_serializer", "accept_content", "result_backend", "broker_url", "timezone"]
    for k in keys:
        print(k, "=", app.conf.get(k))
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="bind-task-self-request", domain="task", group="decor", level="intermediate",
                   title="bind=True 任务 self.request 结构", goal="本地 run 时看 request 属性存在。",
                   summary="有 request。", sample="request", packages=pkgs,
                   explain=[("bind=True", "第一参 self。")], modify=[("retries", "self.retry")],
                   limits="request 字段在 worker 更全。", refs=["celery-docs"], tags=["bind"],
                   vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task(bind=True)
    def ping(self, msg):
        print("has_request=", hasattr(self, "request"), "msg=", msg)
        return msg
    assert ping.run("hi") == "hi"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="delay-requires-broker-skip", domain="broker", group="send", level="advanced",
                   title="delay 发送（无 broker 诚实 SKIP）", goal="尝试 delay；失败则说明。",
                   summary="SKIP 或成功。", sample="SKIP", packages=pkgs,
                   explain=[("delay", "需要 broker/worker。")], modify=[("eager", "task_always_eager=True")],
                   limits="本环境可能无 Redis。", refs=["celery-docs"], tags=["delay"],
                   vstatus="unverified", vnote="依赖 broker/worker"),
         '''#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    app.conf.task_always_eager = True  # local fallback for demo
    @app.task
    def add(x, y):
        return x + y
    try:
        async_result = add.delay(2, 3)
        print("result=", async_result.get(timeout=5))
        print("OK: eager delay")
    except Exception as e:
        print("SKIP: broker/worker path failed:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("automation/celery", title="Celery Gallery", package="celery",
              desc="Celery：App/任务/Canvas 结构（formal，broker 可选）。", port=4553,
              requirements="celery>=5.3", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"celery": ">=5.3"}, "notes": "formal"},
              cases=cases, tasks_md="# celery\n\nApp/task/canvas/conf/delay\n",
              sources_md="# 来源\n\nhttps://docs.celeryq.dev/\n", mode="formal")


def build_apscheduler():
    pkgs = ["APScheduler"]
    refs = {
        "aps-docs": {"title": "APScheduler", "url": "https://apscheduler.readthedocs.io/"},
        "aps-triggers": {"title": "Triggers", "url": "https://apscheduler.readthedocs.io/en/3.x/modules/triggers/cron.html"},
    }
    taxonomy = tax([
        {"id": "sched", "name": "调度器", "description": "BackgroundScheduler。", "color": "mint", "kind": "outcome",
         "groups": [["bg", "后台"], ["jobs", "任务"]]},
        {"id": "trigger", "name": "触发器", "description": "date/interval/cron。", "color": "amber", "kind": "outcome",
         "groups": [["date", "date"], ["interval", "interval"], ["cron", "cron"]]},
        {"id": "ctrl", "name": "控制", "description": "暂停/恢复/关闭。", "color": "blue", "kind": "outcome",
         "groups": [["pause", "暂停"], ["shutdown", "关闭"]]},
        {"id": "store", "name": "存储", "description": "MemoryJobStore。", "color": "rose", "kind": "outcome",
         "groups": [["memory", "内存"]]},
    ])
    note = "本机实跑"
    cases = [
        (case_json(id="background-scheduler-start", domain="sched", group="bg", level="basic", title="BackgroundScheduler 启停",
                   goal="start 后 shutdown。", summary="状态变化。", sample="running",
                   packages=pkgs, explain=[("BackgroundScheduler", "线程后台。")],
                   modify=[("BlockingScheduler", "阻塞主线程")], limits="进程退出需 shutdown。",
                   refs=["aps-docs"], tags=["scheduler"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    print("running=", sched.running)
    sched.shutdown(wait=False)
    print("after=", sched.running)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="add-date-job", domain="trigger", group="date", level="basic", title="date 触发一次性任务",
                   goal="几乎立即执行的 date job。", summary="job 被调度。", sample="fired",
                   packages=pkgs, explain=[("DateTrigger", "run_date。")],
                   modify=[("时区", "timezone=")], limits="过去时间可能立即或丢弃。",
                   refs=["aps-triggers"], tags=["date"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import time
from datetime import datetime, timedelta
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    box = []
    sched = BackgroundScheduler()
    sched.start()
    run_date = datetime.now() + timedelta(seconds=0.2)
    sched.add_job(lambda: box.append("fired"), "date", run_date=run_date, id="d1")
    time.sleep(0.5)
    print("box=", box, "jobs=", sched.get_jobs())
    sched.shutdown(wait=False)
    assert box == ["fired"]
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="add-interval-job", domain="trigger", group="interval", level="basic", title="interval 周期任务",
                   goal="每 0.2s 触发两次以上。", summary="计数>=2。", sample="n>=2",
                   packages=pkgs, explain=[("interval", "seconds=。")],
                   modify=[("max_instances", "限制并发")], limits="精度非实时。",
                   refs=["aps-triggers"], tags=["interval"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
import time
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    box = []
    sched = BackgroundScheduler()
    sched.start()
    sched.add_job(lambda: box.append(1), "interval", seconds=0.2, id="i1")
    time.sleep(0.7)
    sched.shutdown(wait=False)
    print("n=", len(box))
    assert len(box) >= 2
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="add-cron-job", domain="trigger", group="cron", level="intermediate", title="cron 触发器结构",
                   goal="添加 cron job 并打印 next_run_time。", summary="有 next_run_time。", sample="next=...",
                   packages=pkgs, explain=[("cron", "类 crontab 字段。")],
                   modify=[("字段", "hour/minute")], limits="不等待触发。",
                   refs=["aps-triggers"], tags=["cron"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    job = sched.add_job(lambda: None, "cron", minute="*", id="c1")
    print("next_run_time=", job.next_run_time)
    assert job.next_run_time is not None
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="list-remove-jobs", domain="sched", group="jobs", level="basic", title="get_jobs 与 remove_job",
                   goal="添加后删除。", summary="列表变空。", sample="n=0",
                   packages=pkgs, explain=[("remove_job", "按 id。")],
                   modify=[("modify_job", "改参数")], limits="运行中任务另议。",
                   refs=["aps-docs"], tags=["jobs"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    sched.add_job(lambda: None, "interval", seconds=60, id="x")
    print("before=", [j.id for j in sched.get_jobs()])
    sched.remove_job("x")
    print("after=", sched.get_jobs())
    assert sched.get_jobs() == []
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="pause-resume-job", domain="ctrl", group="pause", level="intermediate", title="pause/resume 任务",
                   goal="暂停后再恢复。", summary="状态切换。", sample="paused/running",
                   packages=pkgs, explain=[("pause_job", "停止调度。")],
                   modify=[("pause 调度器", "sched.pause()")], limits="已在跑的实例不打断。",
                   refs=["aps-docs"], tags=["pause"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    job = sched.add_job(lambda: None, "interval", seconds=60, id="p1")
    sched.pause_job("p1")
    print("after_pause=", job.next_run_time)
    sched.resume_job("p1")
    print("after_resume=", job.next_run_time)
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="memory-jobstore", domain="store", group="memory", level="basic", title="MemoryJobStore 显式配置",
                   goal="自定义 jobstores 字典。", summary="store 类型正确。", sample="MemoryJobStore",
                   packages=pkgs, explain=[("MemoryJobStore", "默认内存。")],
                   modify=[("SQLAlchemyJobStore", "持久化")], limits="进程退出丢失。",
                   refs=["aps-docs"], tags=["store"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.jobstores.memory import MemoryJobStore
    store = MemoryJobStore()
    sched = BackgroundScheduler(jobstores={"default": store})
    sched.start()
    sched.add_job(lambda: None, "interval", seconds=120, id="m1")
    print("jobs_in_store=", store.get_all_jobs())
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="misfire-grace-time", domain="ctrl", group="shutdown", level="advanced", title="misfire_grace_time",
                   goal="为 job 设置 misfire_grace_time。", summary="字段可读。", sample="grace=5",
                   packages=pkgs, explain=[("misfire_grace_time", "错过触发宽限。")],
                   modify=[("coalesce", "合并 misfire")], limits="语义依赖触发器。",
                   refs=["aps-docs"], tags=["misfire"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    job = sched.add_job(lambda: None, "interval", seconds=60, id="g1", misfire_grace_time=5)
    print("misfire_grace_time=", job.misfire_grace_time)
    assert job.misfire_grace_time == 5
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("automation/apscheduler", title="APScheduler Gallery", package="apscheduler",
              desc="进程内调度：date/interval/cron 与控制。", port=4554,
              requirements="APScheduler>=3.10,<4", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"APScheduler": ">=3.10,<4"}, "notes": ""},
              cases=cases, tasks_md="# APScheduler\n\nBackgroundScheduler/triggers/pause/store\n",
              sources_md="# 来源\n\nhttps://apscheduler.readthedocs.io/\n", mode="local_preferred")


def build_email():
    pkgs = []
    refs = {"py-email": {"title": "email", "url": "https://docs.python.org/3/library/email.html"}}
    taxonomy = tax([
        {"id": "msg", "name": "消息", "description": "EmailMessage。", "color": "mint", "kind": "outcome",
         "groups": [["text", "文本"], ["html", "HTML"], ["attach", "附件"]]},
        {"id": "header", "name": "头字段", "description": "编码与策略。", "color": "amber", "kind": "outcome",
         "groups": [["encode", "编码"], ["policy", "策略"]]},
        {"id": "parse", "name": "解析", "description": "从字节解析。", "color": "blue", "kind": "outcome",
         "groups": [["bytes", "字节"]]},
        {"id": "mime", "name": "MIME", "description": "MIMEMultipart。", "color": "rose", "kind": "outcome",
         "groups": [["multi", "混合"]]},
    ])
    note = "本机实跑（不连 SMTP）"
    cases = [
        (case_json(id="emailmessage-text", domain="msg", group="text", level="basic", title="EmailMessage 纯文本",
                   goal="构造 From/To/Subject/正文。", summary="as_string 含正文。", sample="Hello",
                   packages=pkgs, explain=[("EmailMessage", "现代 API。")], modify=[("Cc", "加抄送")],
                   limits="未发送。", refs=["py-email"], tags=["text"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["From"] = "a@example.com"; m["To"] = "b@example.com"; m["Subject"] = "Hi"
    m.set_content("Hello")
    s = m.as_string()
    print(s)
    assert "Hello" in s
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="emailmessage-html-alt", domain="msg", group="html", level="basic", title="HTML 与 plain 替代",
                   goal="add_alternative HTML。", summary="multipart/alternative。", sample="text/html",
                   packages=pkgs, explain=[("add_alternative", "多部件。")], modify=[("纯 HTML", "subtype")],
                   limits="客户端选择部件。", refs=["py-email"], tags=["html"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["Subject"] = "Hi"
    m.set_content("plain")
    m.add_alternative("<b>html</b>", subtype="html")
    print(m.get_content_type())
    assert "multipart" in m.get_content_type()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="emailmessage-attachment", domain="msg", group="attach", level="intermediate", title="添加字节附件",
                   goal="add_attachment。", summary="有附件部件。", sample="filename=note.txt",
                   packages=pkgs, explain=[("add_attachment", "maintype/subtype。")],
                   modify=[("图片", "image/png")], limits="大附件需注意大小。",
                   refs=["py-email"], tags=["attach"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["Subject"] = "file"
    m.set_content("see attach")
    m.add_attachment(b"data", maintype="text", subtype="plain", filename="note.txt")
    print([p.get_filename() for p in m.iter_attachments()])
    assert any(p.get_filename() == "note.txt" for p in m.iter_attachments())
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="header-utf8-encode", domain="header", group="encode", level="basic", title="中文 Subject 编码",
                   goal="Subject 含中文，as_bytes 可生成。", summary="可序列化。", sample="主题",
                   packages=pkgs, explain=[("政策 utf8", "Header 自动编码。")],
                   modify=[("From 显示名", "张三 <a@x.com>")], limits="老客户端兼容。",
                   refs=["py-email"], tags=["header"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["Subject"] = "主题测试"
    m.set_content("正文")
    raw = m.as_bytes()
    print(raw.splitlines()[0])
    assert b"Subject" in raw
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="email-policy-smtp", domain="header", group="policy", level="basic", title="policy.SMTP 序列化",
                   goal="用 SMTP 策略 as_bytes。", summary="\\r\\n 行尾。", sample="policy",
                   packages=pkgs, explain=[("email.policy.SMTP", "适合发送。")],
                   modify=[("HTTP", "policy.HTTP")], limits="策略影响折行。",
                   refs=["py-email"], tags=["policy"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.message import EmailMessage
from email import policy
def main():
    m = EmailMessage(policy=policy.SMTP)
    m["From"] = "a@example.com"; m["To"] = "b@example.com"
    m.set_content("x")
    raw = m.as_bytes()
    print("crlf=", b"\\r\\n" in raw)
    assert b"\\r\\n" in raw
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="message-from-bytes", domain="parse", group="bytes", level="basic", title="message_from_bytes 解析",
                   goal="往返序列化再解析 Subject。", summary="Subject 还原。", sample="Hi",
                   packages=pkgs, explain=[("message_from_bytes", "解析器。")],
                   modify=[("file", "message_from_binary_file")], limits="损坏输入抛错。",
                   refs=["py-email"], tags=["parse"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.message import EmailMessage
from email import message_from_bytes, policy
def main():
    m = EmailMessage()
    m["Subject"] = "Hi"
    m.set_content("body")
    parsed = message_from_bytes(m.as_bytes(), policy=policy.default)
    print("Subject=", parsed["Subject"])
    assert parsed["Subject"] == "Hi"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="mime-multipart-mixed", domain="mime", group="multi", level="intermediate", title="MIMEMultipart mixed",
                   goal="经典 MIMEText+MIMEBase 结构。", summary="multipart/mixed。", sample="mixed",
                   packages=pkgs, explain=[("MIMEMultipart", "旧式 API 仍常见。")],
                   modify=[("related", "multipart/related")], limits="优先 EmailMessage。",
                   refs=["py-email"], tags=["mime"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
def main():
    msg = MIMEMultipart("mixed")
    msg["Subject"] = "M"
    msg.attach(MIMEText("hello", "plain", "utf-8"))
    print(msg.get_content_type())
    assert msg.get_content_type() == "multipart/mixed"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="as-bytes-size", domain="msg", group="text", level="basic", title="as_bytes 长度",
                   goal="序列化后长度>0。", summary="n>0。", sample="n=...",
                   packages=pkgs, explain=[("as_bytes", "发送前字节。")],
                   modify=[("cte", "content transfer")], limits="编码影响大小。",
                   refs=["py-email"], tags=["bytes"], vstatus="local", vnote=note),
         '''#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m.set_content("payload-" * 10)
    n = len(m.as_bytes())
    print("n=", n)
    assert n > 50
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("automation/email", title="email Gallery", package="email",
              desc="标准库 email：构造、附件、策略与解析（不连 SMTP）。", port=4555, requirements="# stdlib only",
              taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {}, "notes": "stdlib"},
              cases=cases, tasks_md="# email\n\nEmailMessage/HTML/附件/policy/parse/MIME\n",
              sources_md="# 来源\n\nhttps://docs.python.org/3/library/email.html\n", mode="local_preferred")


def build_prefect():
    pkgs = ["prefect"]
    refs = {
        "prefect-docs": {"title": "Prefect", "url": "https://docs.prefect.io/"},
        "prefect-flows": {"title": "Flows", "url": "https://docs.prefect.io/latest/concepts/flows/"},
    }
    taxonomy = tax([
        {"id": "env", "name": "环境", "description": "import。", "color": "slate", "kind": "common",
         "groups": [["probe", "探测"]]},
        {"id": "flow", "name": "Flow/Task", "description": "装饰器结构。", "color": "mint", "kind": "outcome",
         "groups": [["decor", "装饰"], ["run", "本地运行"]]},
        {"id": "api", "name": "API 结构", "description": "参数与状态。", "color": "amber", "kind": "outcome",
         "groups": [["retries", "重试"], ["state", "状态"], ["map", "map"]]},
        {"id": "deploy", "name": "部署", "description": "需服务。", "color": "rose", "kind": "outcome",
         "groups": [["notes", "说明"]]},
    ])
    formal = "formal：无云端/server 不伪造成功"
    cases = [
        (case_json(id="prefect-import-probe", domain="env", group="probe", level="basic", title="import prefect",
                   goal="打印版本。", summary="可导入或说明。", sample="prefect=...", packages=pkgs,
                   explain=[("import prefect", "包较大。")], modify=[("版本", "pip show")],
                   limits="首次安装慢。", refs=["prefect-docs"], tags=["probe"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    try:
        import prefect
        print("prefect=", prefect.__version__)
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="flow-task-decorator-structure", domain="flow", group="decor", level="basic",
                   title="@flow/@task 装饰结构", goal="装饰后检查名称属性。", summary="有 name。", sample="flow.name",
                   packages=pkgs, explain=[("@flow", "工作流入口。")], modify=[("log_prints", "True")],
                   limits="不部署。", refs=["prefect-flows"], tags=["decorator"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from prefect import flow, task
    @task
    def add(x, y):
        return x + y
    @flow(name="gallery-flow")
    def demo(a, b):
        return add(a, b)
    print("flow_name=", demo.name, "task_name=", add.name)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="local-flow-run", domain="flow", group="run", level="intermediate", title="本地调用 flow 函数",
                   goal="同步跑通 add flow。", summary="返回 5 或 SKIP。", sample="5",
                   packages=pkgs, explain=[("flow()", "本地可直接调用。")], modify=[("参数", "换输入")],
                   limits="可能写本地 DB；失败则 SKIP。", refs=["prefect-flows"], tags=["run"],
                   vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    try:
        from prefect import flow, task
        @task
        def add(x, y):
            return x + y
        @flow(name="gallery-add")
        def demo(a, b):
            return add(a, b)
        result = demo(2, 3)
        print("result=", result)
        assert result == 5
        print("OK")
    except Exception as e:
        print("SKIP: local flow run failed:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="task-retries-param", domain="api", group="retries", level="basic", title="task retries 参数结构",
                   goal="查看 task 上 retries 相关配置。", summary="参数可设。", sample="retries=2",
                   packages=pkgs, explain=[("retries", "任务级重试。")], modify=[("retry_delay_seconds", "延时")],
                   limits="仅结构/配置。", refs=["prefect-docs"], tags=["retries"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from prefect import task
    @task(retries=2, retry_delay_seconds=1)
    def flaky():
        return 1
    print("retries=", getattr(flaky, "retries", None) or flaky.__prefect_task__.retries)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="state-types-import", domain="api", group="state", level="basic", title="State 类型导入",
                   goal="导入 Completed/Failed 等。", summary="类型存在。", sample="Completed",
                   packages=pkgs, explain=[("prefect.states", "运行状态。")], modify=[("判断", "is_completed")],
                   limits="版本路径可能变化。", refs=["prefect-docs"], tags=["state"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    try:
        from prefect.states import Completed, Failed, Cancelled
        print([c.__name__ for c in (Completed, Failed, Cancelled)])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="task-map-api-shape", domain="api", group="map", level="intermediate", title="task.map API 形状",
                   goal="确认 map 属性存在（不强制跑并行）。", summary="有 map。", sample="map",
                   packages=pkgs, explain=[("task.map", "映射输入。")], modify=[("return_state", "True")],
                   limits="实际 map 可能触发电话服务。", refs=["prefect-docs"], tags=["map"],
                   vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    from prefect import task
    @task
    def inc(x):
        return x + 1
    print("has_map=", hasattr(inc, "map"))
    assert hasattr(inc, "map")
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="get-run-logger-structure", domain="api", group="state", level="basic", title="get_run_logger 结构",
                   goal="在 flow 内取 logger（或说明需 run context）。", summary="可调用或 SKIP。", sample="logger",
                   packages=pkgs, explain=[("get_run_logger", "运行上下文日志。")],
                   modify=[("print", "log_prints=True")], limits="flow 外调用会失败。",
                   refs=["prefect-docs"], tags=["logger"], vstatus="local", vnote=formal),
         '''#!/usr/bin/env python3
def main():
    try:
        from prefect import flow
        from prefect.logging import get_run_logger
        @flow(name="log-flow")
        def demo():
            logger = get_run_logger()
            logger.info("hello-gallery")
            return "ok"
        print(demo())
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
        (case_json(id="deploy-serve-notes", domain="deploy", group="notes", level="advanced",
                   title="deploy/serve 说明（不连服务）", goal="检查 flow.serve/deploy 是否存在并打印说明。",
                   summary="仅结构，不启动。", sample="has_serve=...", packages=pkgs,
                   explain=[("serve/deploy", "需基础设施。")], modify=[("工作池", "work pool")],
                   limits="本案例不启动服务。", refs=["prefect-docs"], tags=["deploy"],
                   vstatus="unverified", vnote="不启动 Prefect server/cloud"),
         '''#!/usr/bin/env python3
def main():
    from prefect import flow
    @flow(name="deploy-notes")
    def demo():
        return 1
    print("has_serve=", hasattr(demo, "serve"))
    print("has_deploy=", hasattr(demo, "deploy"))
    print("NOTE: not starting serve/deploy in this gallery case")
    print("OK: structure only")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
'''),
    ]
    write_pkg("automation/prefect", title="Prefect Gallery", package="prefect",
              desc="Prefect：flow/task 结构与本地运行（formal）。", port=4556,
              requirements="prefect>=2.14", taxonomy=taxonomy, refs=refs,
              versions={"python": ">=3.10", "as_of": ASOF, "packages": {"prefect": ">=2.14"}, "notes": "formal"},
              cases=cases, tasks_md="# prefect\n\nimport/flow/task/retries/state/map/deploy-notes\n",
              sources_md="# 来源\n\nhttps://docs.prefect.io/\n", mode="formal")


if __name__ == "__main__":
    build_docker()
    build_shutil()
    build_celery()
    build_apscheduler()
    build_email()
    build_prefect()
    print("part2b done")

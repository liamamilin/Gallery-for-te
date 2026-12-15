#!/usr/bin/env python3
"""探测 DockerClient 集合属性；无 daemon 时用显式 version 构造，不假装 ping 成功。"""
import docker
from docker.errors import DockerException


def main():
    client = None
    mode = "from_env"
    try:
        client = docker.from_env()
    except DockerException as e:
        # from_env 默认会拉 server version，无 socket 时失败——改用显式 API version 只看对象形状
        print("WARN: from_env 需 daemon:", type(e).__name__)
        mode = "DockerClient(version=explicit)"
        client = docker.DockerClient(
            base_url="unix:///var/run/docker.sock",
            version="1.41",
        )
    names = [n for n in ("images", "containers", "volumes", "networks", "api") if hasattr(client, n)]
    print("mode=", mode)
    print("attrs=", names)
    assert "images" in names and "containers" in names
    try:
        client.close()
    except Exception:
        pass
    print("OK: client shape（未要求 daemon ping）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

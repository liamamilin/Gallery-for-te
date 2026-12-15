#!/usr/bin/env python3
"""inspect containers.run 签名；优先类方法，不依赖 daemon。"""
import inspect

from docker.models.containers import ContainerCollection


def main():
    sig = inspect.signature(ContainerCollection.run)
    params = list(sig.parameters)
    print("params=", params[:15])
    print("signature=", sig)
    # image 常为位置/关键字参数；若为 *args/**kwargs 则看 docstring/注解仍可打印
    assert params, "signature 应非空"
    assert "image" in params or "kwargs" in params or any("image" in p for p in params)
    print("OK: containers.run 签名（类方法，无 daemon）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

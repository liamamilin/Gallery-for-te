"""自定义 Action：解析 key=value 追加到字典。"""
from __future__ import annotations

import argparse


class AppendKV(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        dest = getattr(namespace, self.dest)
        if dest is None:
            dest = {}
        if "=" not in values:
            raise argparse.ArgumentError(self, f"expected key=value, got {values!r}")
        k, v = values.split("=", 1)
        dest[k] = v
        setattr(namespace, self.dest, dest)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("-D", dest="defines", action=AppendKV, default={}, metavar="KEY=VALUE")
    return p


def main() -> None:
    ns = build_parser().parse_args(["-D", "a=1", "-D", "b=2"])
    assert ns.defines == {"a": "1", "b": "2"}
    print(f"defines={ns.defines}")
    print("PASS")


if __name__ == "__main__":
    main()

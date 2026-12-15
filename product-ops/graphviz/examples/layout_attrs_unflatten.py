#!/usr/bin/env python3
"""用 rankdir/newrank/constraint 属性近似 unflatten 展开长链。"""


def main():
    import graphviz
    g = graphviz.Digraph("wide")
    g.graph_attr.update(rankdir="LR", newrank="true", splines="ortho")
    nodes = [f"n{i}" for i in range(8)]
    for n in nodes:
        g.node(n, shape="box")
    for a, b in zip(nodes, nodes[1:]):
        g.edge(a, b, constraint="true")
    g.edge("n0", "n4", style="dashed", constraint="false", label="skip")
    src = g.source
    print("source=")
    print(src)
    assert "newrank" in src and "constraint" in src
    print("OK: layout attrs unflatten-like")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
def main():
    import graphviz
    g = graphviz.Digraph()
    with g.subgraph(name="cluster_0") as c:
        c.attr(label="group")
        c.node("A")
        c.node("B")
        c.edge("A", "B")
    g.edge("B", "C")
    print(g.source)
    assert "cluster_0" in g.source
    print("OK: cluster")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


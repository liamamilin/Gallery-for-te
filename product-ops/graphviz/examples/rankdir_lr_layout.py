#!/usr/bin/env python3
def main():
    import graphviz
    g = graphviz.Digraph(graph_attr={"rankdir": "LR"})
    g.edges([("1", "2"), ("2", "3")])
    print(g.source)
    assert "LR" in g.source
    print("OK: rankdir")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


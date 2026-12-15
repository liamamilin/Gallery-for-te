#!/usr/bin/env python3
def main():
    import graphviz
    g = graphviz.Digraph()
    g.node("A", shape="box", style="filled", fillcolor="lightgrey")
    g.edge("A", "B", color="blue", label="go")
    print(g.source)
    assert "shape=box" in g.source or 'shape="box"' in g.source or "shape = box" in g.source.replace(" ", "")
    print("OK: attrs")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


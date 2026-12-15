#!/usr/bin/env python3
def main():
    import graphviz
    g = graphviz.Digraph()
    g.node("n", label="<<TABLE><TR><TD>Hi</TD></TR></TABLE>>")
    print(g.source)
    assert "TABLE" in g.source
    print("OK: html label")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


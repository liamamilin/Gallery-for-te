#!/usr/bin/env python3

from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "fixtures" / "out"
OUT.mkdir(parents=True, exist_ok=True)
def require_engine():
    import graphviz
    try:
        graphviz.version()
    except Exception as e:
        print("SKIP: graphviz system engine missing:", e)
        return False
    return True

def main():
    import graphviz
    g = graphviz.Digraph("G")
    g.edge("A", "B")
    g.edge("B", "C")
    print(g.source)
    assert "A -> B" in g.source
    print("OK: digraph")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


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
    if not require_engine():
        return 0
    g = graphviz.Digraph()
    g.edge("a", "b")
    data = g.pipe(format="svg")
    print("type=", type(data), "n=", len(data))
    assert data and (b"svg" in data.lower() or "svg" in str(data).lower())
    print("OK: pipe")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


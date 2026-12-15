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
    g = graphviz.Digraph(format="svg")
    g.edge("start", "end")
    out = g.render(filename=str(OUT / "simple"), cleanup=True)
    print("out=", out)
    assert Path(out).exists()
    print("OK: render svg")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


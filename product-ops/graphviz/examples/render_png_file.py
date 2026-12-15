#!/usr/bin/env python3
"""将 Digraph render 为 PNG，写入 fixtures/out。"""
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
    g = graphviz.Digraph(format="png")
    g.node("A", "Start")
    g.node("B", "End")
    g.edge("A", "B")
    out = g.render(filename=str(OUT / "render_png"), cleanup=True)
    p = Path(out)
    print("out=", out)
    print("size=", p.stat().st_size if p.exists() else 0)
    assert p.exists() and p.stat().st_size > 0
    print("OK: render png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

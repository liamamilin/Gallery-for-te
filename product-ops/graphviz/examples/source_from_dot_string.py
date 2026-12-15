#!/usr/bin/env python3
def main():
    import graphviz
    src = graphviz.Source("digraph { hello -> world }")
    print(src.source)
    assert "hello" in src.source
    print("OK: Source")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())


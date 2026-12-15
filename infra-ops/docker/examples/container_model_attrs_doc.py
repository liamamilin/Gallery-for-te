#!/usr/bin/env python3
def main():
    from docker.models.containers import Container
    names = [n for n in dir(Container) if not n.startswith("_")]
    print("methods_sample=", [n for n in ("start", "stop", "logs", "exec_run", "remove") if n in names])
    assert "logs" in names
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

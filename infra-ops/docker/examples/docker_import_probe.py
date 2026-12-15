#!/usr/bin/env python3
def main():
    import docker
    print("docker=", getattr(docker, "__version__", "?"))
    print("OK: import")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

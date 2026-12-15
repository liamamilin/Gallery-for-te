#!/usr/bin/env python3
def main():
    import docker
    from docker.errors import DockerException
    try:
        client = docker.from_env()
        print("ping=", client.ping())
        print("OK: daemon")
    except DockerException as e:
        print("SKIP: daemon unavailable:", type(e).__name__, e)
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

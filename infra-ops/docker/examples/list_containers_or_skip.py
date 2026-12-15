#!/usr/bin/env python3
def main():
    import docker
    from docker.errors import DockerException
    try:
        client = docker.from_env()
        items = client.containers.list(all=True)
        print("n=", len(items))
        for c in items[:5]:
            print("id=", c.short_id, "status=", c.status)
        print("OK")
    except DockerException as e:
        print("SKIP:", type(e).__name__, e)
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

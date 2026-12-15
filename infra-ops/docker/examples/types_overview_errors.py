#!/usr/bin/env python3
def main():
    from docker.errors import DockerException, APIError, ImageNotFound, NotFound
    print([c.__name__ for c in (DockerException, APIError, ImageNotFound, NotFound)])
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

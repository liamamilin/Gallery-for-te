#!/usr/bin/env python3
def main():
    import docker
    from docker import APIClient, DockerClient
    print("APIClient=", APIClient)
    print("DockerClient=", DockerClient)
    print("from_env=", docker.from_env)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

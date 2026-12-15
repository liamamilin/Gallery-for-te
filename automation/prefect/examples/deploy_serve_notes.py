#!/usr/bin/env python3
def main():
    from prefect import flow
    @flow(name="deploy-notes")
    def demo():
        return 1
    print("has_serve=", hasattr(demo, "serve"))
    print("has_deploy=", hasattr(demo, "deploy"))
    print("NOTE: not starting serve/deploy in this gallery case")
    print("OK: structure only")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

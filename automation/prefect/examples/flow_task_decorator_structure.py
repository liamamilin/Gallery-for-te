#!/usr/bin/env python3
def main():
    from prefect import flow, task
    @task
    def add(x, y):
        return x + y
    @flow(name="gallery-flow")
    def demo(a, b):
        return add(a, b)
    print("flow_name=", demo.name, "task_name=", add.name)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

"""Manager.dict：跨进程写共享字典。"""
from multiprocessing import Manager, Process, freeze_support


def write(d, key: str, val: int) -> None:
    d[key] = val * val


def main() -> None:
    freeze_support()
    mgr = Manager()
    try:
        d = mgr.dict()
        procs = [Process(target=write, args=(d, f"w{i}", i + 1)) for i in range(3)]
        for p in procs:
            p.start()
        for p in procs:
            p.join(timeout=10)
            if p.exitcode != 0:
                raise RuntimeError(f"worker exitcode={p.exitcode}")
        data = dict(d)
    finally:
        mgr.shutdown()
    print(f"keys={sorted(data)}")
    assert data == {"w0": 1, "w1": 4, "w2": 9}
    print("PASS")


if __name__ == "__main__":
    main()

"""threading.local 隔离。"""
from threading import Thread, local

tls = local()
vals = {}

def work(name: str, x: int) -> None:
    tls.x = x
    vals[name] = tls.x

def main() -> None:
    t1 = Thread(target=work, args=("A", 1))
    t2 = Thread(target=work, args=("B", 2))
    t1.start(); t2.start()
    t1.join(); t2.join()
    print(f"vals={vals}")
    assert vals == {"A": 1, "B": 2}
    print("PASS")

if __name__ == "__main__":
    main()


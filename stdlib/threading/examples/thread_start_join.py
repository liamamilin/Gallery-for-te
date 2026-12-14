"""Thread start/join。"""
from threading import Thread

out = []

def work(x: int) -> None:
    out.append(x * 2)

def main() -> None:
    t = Thread(target=work, args=(21,))
    t.start()
    t.join(timeout=2)
    print(f"out={out}")
    assert out == [42]
    print("PASS")

if __name__ == "__main__":
    main()


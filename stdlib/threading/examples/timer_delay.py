"""Timer 延迟回调。"""
import time
from threading import Timer

flags = []

def main() -> None:
    t = Timer(0.05, flags.append, args=("tick",))
    t.start()
    time.sleep(0.12)
    t.join(timeout=1)
    print(f"flags={flags}")
    assert flags == ["tick"]
    print("PASS")

if __name__ == "__main__":
    main()


"""accelerator.print。"""
from accelerate import Accelerator

def main() -> None:
    acc = Accelerator()
    acc.print("hello from accelerator")
    print(f"main={acc.is_main_process}")
    assert acc.is_main_process
    print("PASS")

if __name__ == "__main__":
    main()

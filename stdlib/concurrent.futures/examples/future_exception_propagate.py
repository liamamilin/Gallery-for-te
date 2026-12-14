"""Future 中的异常在 result() 时原样抛出。"""
from concurrent.futures import ThreadPoolExecutor


def boom() -> None:
    raise RuntimeError("tool crashed")


def main() -> None:
    with ThreadPoolExecutor() as ex:
        fut = ex.submit(boom)
        try:
            fut.result()
        except RuntimeError as e:
            print("捕获:", e)
            assert str(e) == "tool crashed"
        else:
            raise AssertionError("应抛 RuntimeError")
        assert fut.exception() is not None
    print("PASS")


if __name__ == "__main__":
    main()

"""kw_only dataclass。"""
from dataclasses import dataclass

@dataclass(kw_only=True)
class Cfg:
    host: str
    port: int = 80

def main() -> None:
    c = Cfg(host="h")
    print(c)
    try:
        Cfg("h")  # type: ignore[misc,call-arg]
        raise AssertionError("should require kwargs")
    except TypeError:
        pass
    assert c.port == 80
    print("PASS")

if __name__ == "__main__":
    main()


"""asdict / astuple。"""
from dataclasses import asdict, astuple, dataclass

@dataclass
class Row:
    user: str
    score: int

def main() -> None:
    r = Row("u", 1)
    d = asdict(r)
    t = astuple(r)
    print(d)
    assert d == {"user": "u", "score": 1} and t == ("u", 1)
    print("PASS")

if __name__ == "__main__":
    main()


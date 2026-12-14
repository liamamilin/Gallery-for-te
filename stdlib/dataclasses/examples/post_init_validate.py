"""__post_init__ 校验。"""
from dataclasses import dataclass

@dataclass
class Score:
    value: int

    def __post_init__(self) -> None:
        if self.value < 0:
            raise ValueError("score >= 0")

def main() -> None:
    assert Score(3).value == 3
    try:
        Score(-1)
        raise AssertionError
    except ValueError:
        pass
    print("validated")
    print("PASS")

if __name__ == "__main__":
    main()


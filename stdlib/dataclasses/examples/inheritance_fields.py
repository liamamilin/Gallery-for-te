"""dataclass 继承。"""
from dataclasses import dataclass

@dataclass
class Animal:
    name: str

@dataclass
class Dog(Animal):
    breed: str

def main() -> None:
    d = Dog("n", "lab")
    print(d)
    assert d.name == "n" and d.breed == "lab"
    print("PASS")

if __name__ == "__main__":
    main()


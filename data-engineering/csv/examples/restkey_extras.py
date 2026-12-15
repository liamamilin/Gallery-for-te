import csv
from io import StringIO
def main() -> None:
    f = StringIO("a,b\n1,2,x\n")
    row = next(csv.DictReader(f, restkey="_extra"))
    assert row["a"] == "1" and row["_extra"] == ["x"]; print("PASS")
if __name__ == "__main__": main()

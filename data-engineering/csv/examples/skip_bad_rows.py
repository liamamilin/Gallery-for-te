import csv
from io import StringIO
def main() -> None:
    raw = "a,b\n1,2,3\n4,5\n"; good = []
    reader = csv.reader(StringIO(raw))
    header = next(reader)
    for row in reader:
        if len(row) != len(header):
            continue
        good.append(row)
    assert good == [["4", "5"]]; print("PASS")
if __name__ == "__main__": main()

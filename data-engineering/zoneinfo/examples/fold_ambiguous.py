from datetime import datetime
from zoneinfo import ZoneInfo
def main() -> None:
    tz = ZoneInfo("America/New_York")
    a = datetime(2024, 11, 3, 1, 30, tzinfo=tz, fold=0)
    b = datetime(2024, 11, 3, 1, 30, tzinfo=tz, fold=1)
    print(a.utcoffset(), b.utcoffset(), a.fold, b.fold)
    assert a.fold != b.fold; print("PASS")
if __name__ == "__main__": main()

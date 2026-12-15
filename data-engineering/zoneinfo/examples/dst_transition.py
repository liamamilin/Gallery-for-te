from datetime import datetime
from zoneinfo import ZoneInfo
def main() -> None:
    tz = ZoneInfo("America/New_York")
    jan = datetime(2024, 1, 15, 12, tzinfo=tz).utcoffset()
    jul = datetime(2024, 7, 15, 12, tzinfo=tz).utcoffset()
    print(jan, jul); assert jan != jul; print("PASS")
if __name__ == "__main__": main()

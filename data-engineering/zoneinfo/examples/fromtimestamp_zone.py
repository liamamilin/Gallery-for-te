from datetime import datetime
from zoneinfo import ZoneInfo
def main() -> None:
    dt = datetime.fromtimestamp(0, ZoneInfo("UTC")); print(dt)
    assert dt.year == 1970 and dt.tzinfo.key == "UTC"; print("PASS")
if __name__ == "__main__": main()

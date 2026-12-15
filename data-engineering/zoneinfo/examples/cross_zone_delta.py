from datetime import datetime, timezone
from zoneinfo import ZoneInfo
def main() -> None:
    utc = datetime(2024, 6, 1, 12, 0, tzinfo=timezone.utc)
    sh = utc.astimezone(ZoneInfo("Asia/Shanghai"))
    la = utc.astimezone(ZoneInfo("America/Los_Angeles"))
    print(sh, la); assert sh.hour != la.hour; print("PASS")
if __name__ == "__main__": main()

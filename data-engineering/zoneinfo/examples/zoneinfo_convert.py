from datetime import datetime, timezone
from zoneinfo import ZoneInfo
def main() -> None:
    utc = datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc)
    sh = utc.astimezone(ZoneInfo("Asia/Shanghai"))
    print(sh); assert sh.hour == 8; print("PASS")
if __name__ == "__main__": main()

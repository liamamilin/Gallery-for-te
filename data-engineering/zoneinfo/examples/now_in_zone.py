from datetime import datetime
from zoneinfo import ZoneInfo
def main() -> None:
    now = datetime.now(ZoneInfo("Asia/Tokyo")); print(now)
    assert now.tzinfo is not None and now.tzinfo.key == "Asia/Tokyo"; print("PASS")
if __name__ == "__main__": main()

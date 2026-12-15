from zoneinfo import available_timezones
def main() -> None:
    zones = available_timezones(); print(len(zones))
    assert "Asia/Shanghai" in zones; print("PASS")
if __name__ == "__main__": main()

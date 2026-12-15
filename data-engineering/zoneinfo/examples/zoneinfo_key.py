from zoneinfo import ZoneInfo
def main() -> None:
    z = ZoneInfo("Europe/Paris"); print(z.key); assert z.key == "Europe/Paris"; print("PASS")
if __name__ == "__main__": main()

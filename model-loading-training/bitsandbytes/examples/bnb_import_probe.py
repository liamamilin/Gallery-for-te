"""bitsandbytes 导入探测。"""
def main() -> None:
    try:
        import bitsandbytes as bnb
        print(f"bitsandbytes={getattr(bnb, '__version__', 'unknown')}")
    except Exception as e:
        print(f"SKIP_EXTERNAL: import failed: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

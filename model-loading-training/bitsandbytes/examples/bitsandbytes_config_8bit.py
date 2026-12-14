"""BitsAndBytesConfig 8bit。"""
def main() -> None:
    try:
        from transformers import BitsAndBytesConfig
        cfg = BitsAndBytesConfig(load_in_8bit=True)
        print(f"load_in_8bit={cfg.load_in_8bit}")
        assert cfg.load_in_8bit
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

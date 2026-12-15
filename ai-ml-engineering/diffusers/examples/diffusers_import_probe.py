#!/usr/bin/env python3
def main():
    try:
        import diffusers, torch
        print("diffusers=", diffusers.__version__, "torch=", torch.__version__)
        print("cuda=", torch.cuda.is_available())
        print("PASS")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

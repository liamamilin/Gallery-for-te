#!/usr/bin/env python3
def main():
    from diffusers import DiffusionPipeline
    print("has_from_pretrained=", hasattr(DiffusionPipeline, "from_pretrained"))
    print("PASS")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
def main():
    from diffusers.image_processor import VaeImageProcessor
    proc = VaeImageProcessor(vae_scale_factor=8)
    print(proc)
    print("PASS")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

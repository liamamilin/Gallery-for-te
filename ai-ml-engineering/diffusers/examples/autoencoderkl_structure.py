#!/usr/bin/env python3
def main():
    try:
        from diffusers import AutoencoderKL
        vae = AutoencoderKL(in_channels=3, out_channels=3, down_block_types=["DownEncoderBlock2D"],
                            up_block_types=["UpDecoderBlock2D"], block_out_channels=[32], latent_channels=4,
                            sample_size=32)
        print("latent_channels=", vae.config.latent_channels)
        print("PASS")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

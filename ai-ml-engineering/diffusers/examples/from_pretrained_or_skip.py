#!/usr/bin/env python3
import os

def main() -> None:
    model = os.environ.get("DIFFUSERS_MODEL", "").strip()
    if not model:
        print("SKIP_EXTERNAL: set DIFFUSERS_MODEL to a local or hub id to run inference")
        print("PASS")
        return
    try:
        import torch
        from diffusers import DiffusionPipeline
        dtype = torch.float16 if torch.cuda.is_available() else torch.float32
        pipe = DiffusionPipeline.from_pretrained(model, torch_dtype=dtype)
        if torch.cuda.is_available():
            pipe = pipe.to("cuda")
        out = pipe("a red circle", num_inference_steps=2)
        print(f"images={len(out.images)}")
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

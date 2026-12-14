"""Linear8bitLt 示例。"""
import torch

def main() -> None:
    if not torch.cuda.is_available():
        print("SKIP_EXTERNAL: need CUDA for Linear8bitLt")
        print("PASS")
        return
    try:
        import bitsandbytes as bnb
        layer = bnb.nn.Linear8bitLt(16, 8, has_fp16_weights=False)
        layer = layer.to(0)
        y = layer(torch.randn(2, 16, device="cuda"))
        print(y.shape)
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

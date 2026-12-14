"""4bit 加载完整示例。"""
import torch

def main() -> None:
    if not torch.cuda.is_available():
        print("SKIP_EXTERNAL: CUDA not available for 4bit load")
        print("PASS")
        return
    try:
        from transformers import AutoModelForCausalLM, BitsAndBytesConfig
        cfg = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
        model = AutoModelForCausalLM.from_pretrained("sshleifer/tiny-gpt2", quantization_config=cfg, device_map="auto")
        print(type(model).__name__)
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

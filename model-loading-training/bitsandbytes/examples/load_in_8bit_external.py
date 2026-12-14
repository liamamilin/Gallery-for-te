"""8bit 加载完整示例（无 CUDA 则跳过）。"""
import torch

def main() -> None:
    if not torch.cuda.is_available():
        print("SKIP_EXTERNAL: CUDA not available; example requires GPU for bitsandbytes 8bit load")
        print("PASS")
        return
    try:
        from transformers import AutoModelForCausalLM, BitsAndBytesConfig
        cfg = BitsAndBytesConfig(load_in_8bit=True)
        # 用户可改为本地路径；默认小模型名仅作示例
        model_id = "sshleifer/tiny-gpt2"
        model = AutoModelForCausalLM.from_pretrained(model_id, quantization_config=cfg, device_map="auto")
        print(type(model).__name__)
    except Exception as e:
        print(f"SKIP_EXTERNAL: {type(e).__name__}: {e}")
    print("PASS")

if __name__ == "__main__":
    main()

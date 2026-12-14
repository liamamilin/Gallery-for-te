#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_vllm, model_id

def main():
    require_vllm()
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_id(), trust_remote_code=True)
    # 许多指令模型可用 tokenizer chat template
    tok = llm.get_tokenizer()
    messages = [{"role": "user", "content": "用三个字回答：你好吗？"}]
    if hasattr(tok, "apply_chat_template"):
        prompt = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    else:
        prompt = messages[0]["content"]
    print("prompt_head=", prompt[:120].replace("\n", "\\n"))
    out = llm.generate([prompt], SamplingParams(max_tokens=16, temperature=0))[0]
    print("text=", out.outputs[0].text)
    print("OK: chat template generate")

if __name__ == "__main__":
    main()

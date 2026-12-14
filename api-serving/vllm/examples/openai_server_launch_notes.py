#!/usr/bin/env python3
"""不在本机假装拉起 GPU 服务；打印完整启动与客户端调用命令。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import vllm_importable, model_id

def main():
    ok, info = vllm_importable()
    model = model_id()
    print("importable=", ok, info)
    print("启动服务（需 GPU）:")
    print(f"  vllm serve {model} --host 127.0.0.1 --port 8000")
    print("或:")
    print(f"  python -m vllm.entrypoints.openai.api_server --model {model} --port 8000")
    print("客户端示例:")
    print("from openai import OpenAI")
    print("client = OpenAI(base_url='http://127.0.0.1:8000/v1', api_key='EMPTY')")
    print(f"r = client.chat.completions.create(model='{model}', messages=[{{'role':'user','content':'你好'}}])")
    print("print(r.choices[0].message.content)")
    print("OK: 已给出完整外部启动说明（未伪造本机 GPU server 成功）")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model_name

def main():
    client, mode = make_client()
    if mode == "mock":
        class C:
            response_mime_type = "application/json"
        resp = client.models.generate_content(model=model_name(), contents="city json", config=C())
        obj = json.loads(resp.text)
        print("parsed=", obj)
        assert "city" in obj
        print("OK: JSON mime (mock)")
        return
    from google.genai import types
    cfg = types.GenerateContentConfig(response_mime_type="application/json")
    resp = client.models.generate_content(
        model=model_name(),
        contents='返回 JSON：{"city": string, "temp": number}，城市杭州',
        config=cfg,
    )
    print("text=", resp.text)
    print("parsed=", json.loads(resp.text))
    print("OK: JSON mime")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model_name

def main():
    client, mode = make_client()
    if mode == "mock":
        class Tool: pass
        class C:
            tools = [Tool()]
        resp = client.models.generate_content(model=model_name(), contents="杭州天气", config=C())
        part = resp.candidates[0].content.parts[0]
        print("function_call=", part.function_call.name, part.function_call.args)
        assert part.function_call.name == "get_weather"
        print("OK: function call (mock)")
        return
    from google.genai import types
    weather = types.FunctionDeclaration(
        name="get_weather",
        description="查询天气",
        parameters={
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"],
        },
    )
    cfg = types.GenerateContentConfig(tools=[types.Tool(function_declarations=[weather])])
    resp = client.models.generate_content(model=model_name(), contents="杭州天气怎么样？", config=cfg)
    print("resp=", resp)
    print("OK: function call")

if __name__ == "__main__":
    main()

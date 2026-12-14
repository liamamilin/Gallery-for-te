#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, dump_mock

def main():
    client, mode = make_client()
    if mode == "mock":
        tr = client.trace(name="eval")
        tr.score(name="correctness", value=0.9, comment="人工")
        client.flush()
        print(dump_mock(client))
        assert client.traces[0].scores[0]["value"] == 0.9
    else:
        tr = client.trace(name="eval")
        # 兼容不同 SDK：score 方法签名可能变化
        try:
            client.score(name="correctness", value=0.9, trace_id=getattr(tr, "id", None))
        except Exception as e:
            print("score_call=", type(e).__name__, e)
        client.flush()
    print("OK: score mode=", mode)

if __name__ == "__main__":
    main()

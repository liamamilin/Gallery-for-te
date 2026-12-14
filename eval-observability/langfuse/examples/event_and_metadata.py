#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, dump_mock

def main():
    client, mode = make_client()
    if mode == "mock":
        tr = client.trace(name="tools")
        tr.event(name="tool_call", input={"name": "search"}, metadata={"ok": True})
        client.flush()
        print(dump_mock(client))
        assert client.traces[0].events
    else:
        tr = client.trace(name="tools", metadata={"suite": "gallery"})
        try:
            tr.event(name="tool_call")
        except Exception as e:
            print("event_note=", type(e).__name__)
        client.flush()
    print("OK: event mode=", mode)

if __name__ == "__main__":
    main()

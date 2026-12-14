#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, dump_mock, MockLangfuse

def main():
    client, mode = make_client()
    if mode == "mock":
        client.trace(name="t")
        client.flush()
        assert client.flushed
        print(dump_mock(client))
    else:
        client.flush()
        try:
            client.shutdown()
        except Exception:
            pass
    print("OK: flush/shutdown mode=", mode)

if __name__ == "__main__":
    main()

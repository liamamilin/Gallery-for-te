#!/usr/bin/env python3
from sse_starlette.sse import ServerSentEvent


def main():
    ev = ServerSentEvent(data="hello\nworld", event="msg", id="7", retry=3000)
    encoded = ev.encode()
    if isinstance(encoded, bytes):
        encoded = encoded.decode()
    print(repr(encoded))
    assert "event: msg" in encoded
    assert "id: 7" in encoded
    assert "retry: 3000" in encoded
    assert "data: hello" in encoded
    print("OK: ServerSentEvent.encode")


if __name__ == "__main__":
    main()

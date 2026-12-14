"""StreamingResponse + text/event-stream：推送若干 SSE 事件。"""

import json
from collections.abc import Iterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.testclient import TestClient

app = FastAPI(title="streaming-sse-response")


def event_stream() -> Iterator[str]:
    for i in range(3):
        payload = json.dumps({"seq": i, "text": f"tick-{i}"}, ensure_ascii=False)
        yield f"event: tick\ndata: {payload}\n\n"
    yield "event: done\ndata: {\"ok\": true}\n\n"


@app.get("/events")
def events() -> StreamingResponse:
    return StreamingResponse(event_stream(), media_type="text/event-stream")


def main() -> None:
    client = TestClient(app)
    with client.stream("GET", "/events") as resp:
        body = "".join(chunk.decode("utf-8") for chunk in resp.iter_bytes())
    print("status:", resp.status_code)
    print("media :", resp.headers["content-type"].split(";")[0])
    print("--- SSE body ---")
    print(body, end="" if body.endswith("\n") else "\n")
    print("事件数:", body.count("event:"))


if __name__ == "__main__":
    main()

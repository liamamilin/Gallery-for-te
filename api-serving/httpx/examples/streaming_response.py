"""流式响应：aiter_bytes 边读边累计（ASGITransport 需 AsyncClient）。"""

import asyncio

from starlette.applications import Starlette
from starlette.responses import StreamingResponse
from starlette.routing import Route
import httpx


async def stream(request):
    async def body():
        for part in (b"chunk-A\n", b"chunk-B\n", b"chunk-C\n"):
            yield part

    return StreamingResponse(body(), media_type="text/plain")


app = Starlette(routes=[Route("/stream", stream)])


async def run() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream("GET", "/stream") as resp:
            parts = []
            async for chunk in resp.aiter_bytes():
                parts.append(chunk)
                print("got chunk:", chunk)
    print("joined:", b"".join(parts).decode())
    print("chunks:", len(parts))


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()

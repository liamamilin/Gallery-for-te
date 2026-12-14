"""Timeout：细粒度超时配置，并对超时抛出 ReadTimeout。"""

import asyncio

from starlette.applications import Starlette
from starlette.responses import JSONResponse, PlainTextResponse
from starlette.routing import Route
import httpx


async def fast(request):
    return JSONResponse({"ok": True})


async def slow(request):
    await asyncio.sleep(0.2)
    return PlainTextResponse("late")


app = Starlette(
    routes=[
        Route("/fast", fast),
        Route("/slow", slow),
    ]
)


async def run() -> None:
    timeout = httpx.Timeout(connect=1.0, read=0.05, write=1.0, pool=1.0)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://test", timeout=timeout
    ) as client:
        ok = await client.get("/fast")
        print("fast:", ok.status_code, ok.json())
        try:
            await client.get("/slow")
        except httpx.ReadTimeout as exc:
            print("slow: ReadTimeout", type(exc).__name__)
    print("timeout cfg:", timeout)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()

"""AsyncClient：在 async with 中发请求并复用连接语义。"""

import asyncio

from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
import httpx


async def ping(request):
    return JSONResponse({"pong": True})


app = Starlette(routes=[Route("/ping", ping)])


async def run() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r1 = await client.get("/ping")
        r2 = await client.get("/ping")
    print("r1:", r1.status_code, r1.json())
    print("r2:", r2.status_code, r2.json())
    print("client closed after async with")


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()

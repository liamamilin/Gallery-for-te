"""multipart 上传：files= 发送文件字段（AsyncClient + ASGITransport）。"""

import asyncio

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route
import httpx


async def upload(request: Request):
    form = await request.form()
    upload_file = form["file"]
    data = await upload_file.read()
    return JSONResponse(
        {
            "filename": upload_file.filename,
            "size": len(data),
            "preview": data[:16].decode("utf-8", errors="replace"),
        }
    )


app = Starlette(routes=[Route("/upload", upload, methods=["POST"])])


async def run() -> None:
    transport = httpx.ASGITransport(app=app)
    content = b"multipart-demo-bytes"
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/upload",
            files={"file": ("demo.bin", content, "application/octet-stream")},
            data={"note": "gallery"},
        )
    print("status:", r.status_code)
    print("json  :", r.json())


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()

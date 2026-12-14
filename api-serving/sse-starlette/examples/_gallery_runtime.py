#!/usr/bin/env python3
"""sse-starlette Gallery helpers."""
from __future__ import annotations
import asyncio
from sse_starlette.sse import EventSourceResponse, ServerSentEvent
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route


async def gen_hello():
    for i, word in enumerate(["你好", "SSE", "世界"], start=1):
        yield ServerSentEvent(data=word, id=str(i))
        await asyncio.sleep(0.01)


def build_app(handler):
    async def endpoint(request: Request):
        return EventSourceResponse(handler(request))
    return Starlette(routes=[Route("/stream", endpoint)])

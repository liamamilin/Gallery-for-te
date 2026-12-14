#!/usr/bin/env python3
"""Langfuse Gallery：有密钥走真实 SDK；否则用本地内存 Mock 记录结构。"""
from __future__ import annotations
import json
import os
import time
import uuid
from dataclasses import dataclass, field
from typing import Any


def has_keys() -> bool:
    return bool(os.getenv("LANGFUSE_PUBLIC_KEY") and os.getenv("LANGFUSE_SECRET_KEY"))


@dataclass
class MockObservation:
    id: str
    name: str
    type: str
    input: Any = None
    output: Any = None
    metadata: dict = field(default_factory=dict)
    children: list = field(default_factory=list)

    def end(self, **kwargs):
        self.output = kwargs.get("output", self.output)
        self.metadata.update({k: v for k, v in kwargs.items() if k != "output"})
        return self

    def update(self, **kwargs):
        if "output" in kwargs:
            self.output = kwargs["output"]
        self.metadata.update({k: v for k, v in kwargs.items() if k != "output"})
        return self

    def score(self, **kwargs):
        self.metadata.setdefault("scores", []).append(kwargs)
        return self


@dataclass
class MockTrace:
    id: str
    name: str
    observations: list = field(default_factory=list)
    scores: list = field(default_factory=list)
    events: list = field(default_factory=list)

    def span(self, name: str, **kwargs):
        obs = MockObservation(id=str(uuid.uuid4()), name=name, type="span", input=kwargs.get("input"))
        self.observations.append(obs)
        return obs

    def generation(self, name: str, **kwargs):
        obs = MockObservation(
            id=str(uuid.uuid4()),
            name=name,
            type="generation",
            input=kwargs.get("input"),
            metadata={"model": kwargs.get("model"), "usage": kwargs.get("usage")},
        )
        self.observations.append(obs)
        return obs

    def event(self, name: str, **kwargs):
        self.events.append({"name": name, **kwargs})
        return self

    def score(self, **kwargs):
        self.scores.append(kwargs)
        return self

    def update(self, **kwargs):
        return self


class MockLangfuse:
    def __init__(self):
        self.traces: list[MockTrace] = []
        self.flushed = False

    def trace(self, name: str = "trace", **kwargs):
        t = MockTrace(id=str(uuid.uuid4()), name=name)
        self.traces.append(t)
        return t

    def flush(self):
        self.flushed = True

    def shutdown(self):
        self.flush()


def make_client():
    if has_keys() and not os.getenv("LANGFUSE_FORCE_MOCK"):
        from langfuse import Langfuse
        client = Langfuse()
        return client, "external"
    return MockLangfuse(), "mock"


def dump_mock(client: MockLangfuse) -> str:
    payload = {
        "traces": [
            {
                "id": t.id,
                "name": t.name,
                "observations": [
                    {"id": o.id, "name": o.name, "type": o.type, "input": o.input, "output": o.output, "metadata": o.metadata}
                    for o in t.observations
                ],
                "scores": t.scores,
                "events": t.events,
            }
            for t in client.traces
        ],
        "flushed": client.flushed,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)

#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_tracer
from opentelemetry import baggage, context

def main():
    tracer, provider = setup_tracer()
    ctx = baggage.set_baggage("tenant", "acme")
    token = context.attach(ctx)
    try:
        with tracer.start_as_current_span("with-baggage") as span:
            span.set_attribute("tenant", baggage.get_baggage("tenant"))
            print("tenant=", baggage.get_baggage("tenant"))
            assert baggage.get_baggage("tenant") == "acme"
    finally:
        context.detach(token)
    provider.force_flush()
    print("OK: baggage attach")

if __name__ == "__main__":
    main()

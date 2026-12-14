#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_tracer

def main():
    tracer, provider = setup_tracer()
    with tracer.start_as_current_span("work") as span:
        span.set_attribute("http.method", "GET")
        span.set_attribute("http.route", "/health")
        span.add_event("cache_miss", {"key": "user:1"})
        print("attrs_set=True")
    provider.force_flush()
    print("OK: attributes + events")

if __name__ == "__main__":
    main()

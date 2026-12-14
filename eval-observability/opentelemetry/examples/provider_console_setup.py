#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_tracer

def main():
    tracer, provider = setup_tracer()
    with tracer.start_as_current_span("bootstrap") as span:
        span.set_attribute("ok", True)
        print("span=", span.get_span_context().span_id)
    provider.force_flush()
    print("OK: TracerProvider + ConsoleSpanExporter")

if __name__ == "__main__":
    main()

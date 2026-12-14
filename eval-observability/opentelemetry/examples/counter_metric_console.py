#!/usr/bin/env python3
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_meter

def main():
    meter, provider = setup_meter()
    counter = meter.create_counter("gallery.requests", unit="1", description="demo counter")
    counter.add(1, {"route": "/v1/chat"})
    counter.add(2, {"route": "/v1/chat"})
    time.sleep(0.8)
    provider.force_flush()
    print("OK: Counter 导出到 ConsoleMetricExporter")

if __name__ == "__main__":
    main()

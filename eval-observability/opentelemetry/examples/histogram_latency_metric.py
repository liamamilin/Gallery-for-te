#!/usr/bin/env python3
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_meter

def main():
    meter, provider = setup_meter()
    hist = meter.create_histogram("gallery.latency_ms", unit="ms")
    for ms in (12.0, 30.0, 18.0):
        hist.record(ms, {"op": "infer"})
    time.sleep(0.8)
    provider.force_flush()
    print("OK: Histogram 记录延迟")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_tracer

def main():
    tracer, provider = setup_tracer()
    with tracer.start_as_current_span("parent") as parent:
        with tracer.start_as_current_span("child") as child:
            assert child.get_span_context().trace_id == parent.get_span_context().trace_id
            print("trace_id=", format(parent.get_span_context().trace_id, "032x"))
            print("parent_span=", format(parent.get_span_context().span_id, "016x"))
            print("child_span=", format(child.get_span_context().span_id, "016x"))
    provider.force_flush()
    print("OK: nested parent/child spans")

if __name__ == "__main__":
    main()

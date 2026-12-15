#!/usr/bin/env python3
import time
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    box = []
    sched = BackgroundScheduler()
    sched.start()
    sched.add_job(lambda: box.append(1), "interval", seconds=0.2, id="i1")
    time.sleep(0.7)
    sched.shutdown(wait=False)
    print("n=", len(box))
    assert len(box) >= 2
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

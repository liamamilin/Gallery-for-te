#!/usr/bin/env python3
import time
from datetime import datetime, timedelta
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    box = []
    sched = BackgroundScheduler()
    sched.start()
    run_date = datetime.now() + timedelta(seconds=0.2)
    sched.add_job(lambda: box.append("fired"), "date", run_date=run_date, id="d1")
    time.sleep(0.5)
    print("box=", box, "jobs=", sched.get_jobs())
    sched.shutdown(wait=False)
    assert box == ["fired"]
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    sched.add_job(lambda: None, "interval", seconds=60, id="x")
    print("before=", [j.id for j in sched.get_jobs()])
    sched.remove_job("x")
    print("after=", sched.get_jobs())
    assert sched.get_jobs() == []
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

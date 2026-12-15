#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    job = sched.add_job(lambda: None, "interval", seconds=60, id="g1", misfire_grace_time=5)
    print("misfire_grace_time=", job.misfire_grace_time)
    assert job.misfire_grace_time == 5
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

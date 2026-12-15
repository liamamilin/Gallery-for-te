#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    job = sched.add_job(lambda: None, "cron", minute="*", id="c1")
    print("next_run_time=", job.next_run_time)
    assert job.next_run_time is not None
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

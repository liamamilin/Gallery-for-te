#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    job = sched.add_job(lambda: None, "interval", seconds=60, id="p1")
    sched.pause_job("p1")
    print("after_pause=", job.next_run_time)
    sched.resume_job("p1")
    print("after_resume=", job.next_run_time)
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

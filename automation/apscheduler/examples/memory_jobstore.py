#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.jobstores.memory import MemoryJobStore
    store = MemoryJobStore()
    sched = BackgroundScheduler(jobstores={"default": store})
    sched.start()
    sched.add_job(lambda: None, "interval", seconds=120, id="m1")
    print("jobs_in_store=", store.get_all_jobs())
    sched.shutdown(wait=False)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

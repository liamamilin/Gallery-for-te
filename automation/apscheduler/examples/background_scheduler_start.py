#!/usr/bin/env python3
def main():
    from apscheduler.schedulers.background import BackgroundScheduler
    sched = BackgroundScheduler()
    sched.start()
    print("running=", sched.running)
    sched.shutdown(wait=False)
    print("after=", sched.running)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())

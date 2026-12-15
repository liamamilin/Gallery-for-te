#!/usr/bin/env python3
"""shutdown(wait=True)：等待短任务完成。"""
import time
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler


def main() -> int:
    done = {"ok": False}

    def work():
        time.sleep(0.25)
        done["ok"] = True

    sched = BackgroundScheduler()
    sched.start()
    sched.add_job(work, "date", run_date=datetime.now() + timedelta(seconds=0.1), id="w")
    time.sleep(0.15)
    sched.shutdown(wait=True)
    print("done=", done["ok"])
    assert done["ok"] is True
    print("OK: shutdown wait")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

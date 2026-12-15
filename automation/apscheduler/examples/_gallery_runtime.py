#!/usr/bin/env python3
"""APScheduler Gallery 公共运行时。"""
from __future__ import annotations

from apscheduler.schedulers.background import BackgroundScheduler


def make_scheduler(**kwargs) -> BackgroundScheduler:
    sched = BackgroundScheduler(**kwargs)
    return sched

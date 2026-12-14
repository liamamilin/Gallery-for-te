#!/usr/bin/env python3
"""Ray Gallery：本地 ray.init。"""
from __future__ import annotations
import os
import ray

_INITED = False

def ensure_ray():
    global _INITED
    if ray.is_initialized():
        return
    # 限制资源，避免占满机器
    ray.init(num_cpus=2, ignore_reinit_error=True, include_dashboard=False, logging_level="error")
    _INITED = True

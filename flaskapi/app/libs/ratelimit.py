#!/usr/bin/env python3
# -*- coding:utf-8 -*-
"""轻量级固定窗口限流：优先 Redis，不可用时退化到进程内计数器。"""

import time
import threading
from flask import current_app

_memory_limits = {}
_memory_lock = threading.Lock()


def _increment(key, window_seconds):
    client = current_app.extensions.get('redis')
    if client is not None:
        try:
            count = int(client.incr(key))
            if count == 1 or client.ttl(key) < 0:
                client.expire(key, window_seconds)
            ttl = client.ttl(key)
            return count, max(int(ttl) if ttl is not None else window_seconds, 0)
        except Exception as exc:
            current_app.logger.error(f'[ratelimit] Redis限流失败，降级到内存限流: {str(exc)}')

    now = time.time()
    with _memory_lock:
        if len(_memory_limits) > 5000:
            expired = [k for k, (reset, _) in _memory_limits.items() if reset <= now]
            for k in expired:
                _memory_limits.pop(k, None)
        reset, count = _memory_limits.get(key, (now + window_seconds, 0))
        if now >= reset:
            reset, count = now + window_seconds, 0
        count += 1
        _memory_limits[key] = (reset, count)
        return count, max(int(reset - now), 0)


def check_rate_limit(bucket, identity, limit, window_seconds):
    """返回 (是否允许, 剩余次数, 重试等待秒数)。"""
    identity = identity or 'unknown'
    window = max(int(window_seconds), 1)
    window_id = int(time.time() // window)
    key = f'rate:{bucket}:{identity}:{window_id}'
    count, retry_after = _increment(key, window)
    return count <= limit, max(limit - count, 0), retry_after

def watchdog_ok(last_heartbeat_ms: float, now_ms: float, timeout_ms: float) -> bool:
    return (now_ms - last_heartbeat_ms) <= timeout_ms

from .fundamentals import meets_realtime_deadline
from .implementation import watchdog_ok
if __name__ == "__main__":
    print({"100hz_ok": meets_realtime_deadline(2.0, 6.0, 1.0, 10.0), "wd_ok": watchdog_ok(100, 140, 50)})

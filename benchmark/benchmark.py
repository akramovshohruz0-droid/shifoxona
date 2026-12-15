"""Monolit va modernizatsiya qilingan variantning javob vaqtini taqqoslash.

Ishlatish:
  python benchmark/benchmark.py http://localhost:5002 http://localhost:5000 -n 200
  (birinchi URL — eski monolit, ikkinchisi — mikroservisli variant)
Resurs sarfi uchun (Docker): docker stats --no-stream
"""
import argparse
import statistics
import time

import requests


def run(base, n, path):
    times = []
    s = requests.Session()
    s.get(base + path, timeout=10)  # isitish
    for _ in range(n):
        t = time.perf_counter()
        r = s.get(base + path, timeout=10)
        r.raise_for_status()
        times.append((time.perf_counter() - t) * 1000)
    times.sort()
    return dict(url=base, n=n, avg=statistics.mean(times), median=statistics.median(times),
                p95=times[int(0.95 * (len(times) - 1))], max=times[-1])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("-n", type=int, default=100)
    ap.add_argument("--path", default="/api/reminders?hours=720")
    a = ap.parse_args()
    print(f"{'URL':32}{'avg ms':>9}{'median':>9}{'p95':>9}{'max':>9}")
    for u in a.urls:
        r = run(u.rstrip("/"), a.n, a.path)
        print(f"{r['url']:32}{r['avg']:9.2f}{r['median']:9.2f}{r['p95']:9.2f}{r['max']:9.2f}")

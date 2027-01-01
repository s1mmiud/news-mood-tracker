"""Download headlines (Google News feeds) and daily prices (Yahoo Finance).

Run: python collect.py 2026-10-01 2026-12-31
Every response is saved, so a stopped run carries on where it left off.
"""

import datetime as dt
import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from mood.companies import COMPANIES

RAW = Path(__file__).parent / "data" / "raw"
WINDOW_DAYS = 4  # each feed returns at most 100 headlines, so ask for a few days at a time
PAUSE = 1.2


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()


def prices():
    for symbol in COMPANIES:
        path = RAW / "prices" / f"{symbol}.json"
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        body = fetch(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.NS?range=1y&interval=1d")
        assert json.loads(body)["chart"]["result"], symbol
        path.write_bytes(body)
        time.sleep(0.5)
    print("prices saved for", len(COMPANIES), "companies", flush=True)


def news(start, end):
    jobs = []
    for symbol, (_, query, _) in COMPANIES.items():
        for day in (start + dt.timedelta(days=k) for k in range(0, (end - start).days, WINDOW_DAYS)):
            path = RAW / "news" / f"{symbol}_{day}.xml"
            if not path.exists():
                q = urllib.parse.quote(f"({query}) after:{day} before:{min(day + dt.timedelta(days=WINDOW_DAYS), end)}")
                jobs.append((path, f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"))
    failed = []

    def one(job):
        path, url = job
        if len(failed) >= 15:  # stop rather than hammer a site that is refusing
            return
        try:
            path.write_bytes(fetch(url))
        except Exception as e:
            failed.append(path.name)
            print("failed", path.name, e, flush=True)
            time.sleep(15)
        time.sleep(PAUSE)

    with ThreadPoolExecutor(3) as pool:
        for n, _ in enumerate(pool.map(one, jobs), 1):
            if n % 50 == 0:
                print(n, "of", len(jobs), flush=True)
    print("finished,", len(failed), "failed; run again to retry them", flush=True)


if __name__ == "__main__":
    prices()
    news(*(dt.date.fromisoformat(a) for a in sys.argv[1:3]))

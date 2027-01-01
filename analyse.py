"""Does headline mood say anything about the next day's share price?

The main test was fixed before looking at any result: the average daily rank correlation
between a company's mood and its next-day return, compared with the other companies.

Run: python analyse.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from mood.companies import COMPANIES
from mood.news import parse
from mood.score import score

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
MIN_COMPANIES = 8  # skip days when too few companies were in the news to rank


def known_by(published):
    """The latest time a headline could have appeared.

    Older items carry only a date, stamped as midnight in California (07:00 or 08:00 UTC),
    so the real time could be any point in the following 24 hours.
    """
    date_only = published.minute == published.second == 0 and published.hour in (7, 8)
    return published + pd.Timedelta(hours=24) if date_only else published


def load_headlines():
    rows = [{"symbol": path.name.split("_")[0], **h} for path in sorted((RAW / "news").glob("*.xml"))
            for h in parse(path.read_bytes(), path.name.split("_")[0])]
    df = pd.DataFrame(rows)
    df["published"] = pd.to_datetime(df["published"], utc=True)
    df = df.sort_values("published")
    key = df["title"].str.lower().str.replace(r"\W+", " ", regex=True).str.strip()
    df = df[~pd.DataFrame({"s": df["symbol"], "k": key}).duplicated()].reset_index(drop=True)
    df["known_by"] = df["published"].map(known_by)
    df["mood"] = [score(t)["mood"] for t in df["title"]]
    return df


def load_prices():
    out = {}
    for symbol in COMPANIES:
        r = json.loads((RAW / "prices" / f"{symbol}.json").read_text())["chart"]["result"][0]
        days = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("Asia/Kolkata").normalize()
        out[symbol] = pd.Series(r["indicators"]["adjclose"][0]["adjclose"], index=days).groupby(level=0).last()
    return pd.DataFrame(out).dropna()


def daily_table(headlines, prices):
    """One row per company and trading day, using only headlines known before that day's close."""
    closes = prices.index + pd.Timedelta(hours=15, minutes=30)
    at = closes.searchsorted(headlines["known_by"].dt.tz_convert("Asia/Kolkata"))
    h = headlines[at < len(closes)].assign(day=prices.index[at[at < len(closes)]])
    mood = h.groupby(["day", "symbol"])["mood"].agg(["mean", "size"])
    excess = lambda r: r.sub(r.mean(axis=1), axis=0)
    after = excess(prices.shift(-1) / prices - 1).stack()
    around = excess(prices / prices.shift(2) - 1).stack()
    t = mood.rename(columns={"mean": "mood", "size": "headlines"})
    t["after"], t["around"] = after.reindex(t.index), around.reindex(t.index)
    return t.dropna().reset_index()


def rank_test(table, column, n=5000, seed=7):
    """Average daily rank correlation, a 95% range from resampling days and a shuffle p-value."""
    rng = np.random.default_rng(seed)
    actual, shuffled = [], []
    for _, d in table.groupby("day"):
        if len(d) < MIN_COMPANIES or d["mood"].nunique() < 3:
            continue
        z = lambda v: (v - v.mean()) / np.sqrt(((v - v.mean()) ** 2).sum())
        a, b = z(d["mood"].rank().to_numpy()), z(d[column].rank().to_numpy())
        actual.append(a @ b)
        shuffled.append(rng.permuted(np.tile(a, (n, 1)), axis=1) @ b)
    actual, shuffled = np.array(actual), np.mean(shuffled, axis=0)
    boot = actual[rng.integers(len(actual), size=(n, len(actual)))].mean(axis=1)
    return {"correlation": float(actual.mean()), "range": [float(v) for v in np.percentile(boot, [2.5, 97.5])],
            "p_value": float((1 + (np.abs(shuffled) >= abs(actual.mean())).sum()) / (n + 1)), "days": len(actual)}


def thirds(table, column):
    """Average return, in percent, of each day's gloomiest, middle and cheeriest third."""
    t = table[table.groupby("day")["mood"].transform("size") >= MIN_COMPANIES].copy()
    pct = t.groupby("day")["mood"].rank(pct=True)
    t["third"] = np.where(pct <= 1 / 3, "low", np.where(pct > 2 / 3, "high", "middle"))
    return {k: float(100 * v) for k, v in t.groupby("third")[column].mean().items()}


def main():
    headlines, prices = load_headlines(), load_prices()
    table = daily_table(headlines, prices)
    result = {
        "headlines": len(headlines), "first": str(headlines["published"].min().date()),
        "last": str(headlines["published"].max().date()), "company_days": len(table),
        "date_only_share": float((headlines["known_by"] != headlines["published"]).mean()),
        "next_day": rank_test(table, "after"), "around_news": rank_test(table, "around"),
        "next_day_thirds": thirds(table, "after"), "around_news_thirds": thirds(table, "around"),
    }
    (ROOT / "data" / "price_test.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    headlines.to_pickle(RAW / "headlines.pkl")
    table.to_pickle(RAW / "table.pkl")
    print(json.dumps(result, indent=2))
    print(headlines.groupby("symbol").size().to_dict())


if __name__ == "__main__":
    main()

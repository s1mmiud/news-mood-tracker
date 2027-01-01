"""Turn the analysis into the one small file the website reads. Run: python build_site.py"""

import json
from pathlib import Path

import pandas as pd

from analyse import load_prices
from mood.companies import COMPANIES

ROOT = Path(__file__).parent


def main():
    test = json.loads((ROOT / "data" / "price_test.json").read_text(encoding="utf-8"))
    headlines = pd.read_pickle(ROOT / "data" / "raw" / "headlines.pkl")
    prices = load_prices()
    ist = headlines["published"].dt.tz_convert("Asia/Kolkata")
    prices = prices[(prices.index.date >= ist.min().date()) & (prices.index.date <= ist.max().date())]
    at = prices.index.searchsorted(ist.dt.normalize())  # weekend news is shown on the next trading day
    h = headlines[at < len(prices)].assign(slot=at[at < len(prices)])
    companies = []
    for symbol, (name, *_) in COMPANIES.items():
        mine = h[h["symbol"] == symbol]
        by_day = mine.groupby("slot")["mood"].agg(["mean", "size"]).reindex(range(len(prices)))
        companies.append({
            "symbol": symbol, "name": name, "headlines": len(mine), "average": round(float(mine["mood"].mean()), 3),
            "mood": [None if pd.isna(v) else round(float(v), 2) for v in by_day["mean"]],
            "count": [0 if pd.isna(v) else int(v) for v in by_day["size"]],
            "price": [round(float(v), 1) for v in 100 * prices[symbol] / prices[symbol].iloc[0]],
        })
    site = {"days": [str(d.date()) for d in prices.index], "test": test,
            "companies": sorted(companies, key=lambda c: -c["average"])}
    out = ROOT / "web" / "site.json"
    out.write_text(json.dumps(site, separators=(",", ":")), encoding="utf-8")
    print(len(prices), "days,", round(out.stat().st_size / 1024), "KB")
    print([(c["symbol"], c["average"], c["price"][-1]) for c in companies])


if __name__ == "__main__":
    main()

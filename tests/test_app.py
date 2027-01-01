import pytest
from fastapi.testclient import TestClient

import app as site
from mood.news import parse

client = TestClient(site.app)
FEED = """<rss><channel>
<item><title>Infosys profit surges - Mint</title><link>https://x/1</link><pubDate>Mon, 05 Oct 2026 07:00:00 GMT</pubDate><source url="u">Mint</source></item>
<item><title>Infosys Profit Surges! - ET</title><link>https://x/2</link><pubDate>Mon, 05 Oct 2026 08:10:00 GMT</pubDate><source url="u">ET</source></item>
<item><title>Something else - ET</title><link>https://x/3</link><pubDate>Mon, 05 Oct 2026 08:10:00 GMT</pubDate><source url="u">ET</source></item>
</channel></rss>""".encode()


def test_parse_keeps_only_the_company_and_drops_repeats():
    assert [h["title"] for h in parse(FEED, "INFY")] == ["Infosys profit surges"]


def test_score_endpoint():
    r = client.post("/api/score", json={"text": "Shares plunge after profit warning"})
    assert r.status_code == 200 and r.json()["mood"] < 0
    assert client.post("/api/score", json={"text": ""}).status_code == 422
    assert client.post("/api/score", json={"text": "x" * 301}).status_code == 422


def test_live_endpoint(monkeypatch):
    monkeypatch.setattr(site, "latest", lambda s: parse(FEED, s))
    r = client.get("/api/live/INFY")
    assert r.json()["count"] == 1 and r.json()["mood"] > 0 and "s-maxage" in r.headers["cache-control"]
    assert client.get("/api/live/NOPE").status_code == 404


def test_live_endpoint_reports_a_broken_feed(monkeypatch):
    monkeypatch.setattr(site, "latest", lambda s: 1 / 0)
    assert client.get("/api/live/INFY").status_code == 502


def test_page_quotes_the_real_results():
    """The page's text is written by hand, so check its numbers against the saved results."""
    import json
    from pathlib import Path

    root = Path(site.__file__).parent
    page = client.get("/").text
    data = client.get("/site.json").json()
    report = {n: json.loads((root / "data" / f"{n}_report.json").read_text()) for n in ("model", "indian")}
    assert f"{data['test']['headlines']:,} headlines" in page
    assert f"{report['model']['accuracy']:.0%} of new tweets" in page
    assert f"{report['indian']['accuracy']:.0%} of 120" in page
    assert data["test"]["next_day"]["range"][0] < 0 < data["test"]["next_day"]["range"][1]
    assert data["test"]["around_news"]["range"][0] > 0

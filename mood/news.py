"""Read a Google News feed into clean headlines about one company."""

import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

from .companies import COMPANIES, EXCLUDE

FEED = "https://news.google.com/rss/search?hl=en-IN&gl=IN&ceid=IN:en&q="


def parse(body, symbol):
    """Headlines that really name the company, newest first, without repeats."""
    out, seen = [], set()
    for item in ET.fromstring(body).iter("item"):
        source = item.findtext("source") or ""
        title = (item.findtext("title") or "").removesuffix(f" - {source}").strip()
        key = re.sub(r"\W+", " ", title.lower()).strip()
        if key in seen or not re.search(COMPANIES[symbol][2], title) or re.search(EXCLUDE, title):
            continue
        seen.add(key)
        out.append({"title": title, "source": source, "link": item.findtext("link"),
                    "published": parsedate_to_datetime(item.findtext("pubDate"))})
    return sorted(out, key=lambda h: h["published"], reverse=True)


def latest(symbol, days=7, timeout=8):
    url = FEED + urllib.parse.quote(f"({COMPANIES[symbol][1]}) when:{days}d")
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return parse(response.read(5_000_000), symbol)

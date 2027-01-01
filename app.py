"""The website and its API. Vercel finds `app` here; locally run: python -m uvicorn app:app"""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from mood.companies import COMPANIES
from mood.news import latest
from mood.score import score

WEB = Path(__file__).parent / "web"
app = FastAPI(title="News Mood Tracker", docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)


class Headline(BaseModel):
    text: str = Field(min_length=1, max_length=300)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB / "index.html", headers={"Cache-Control": "public, max-age=0, s-maxage=600"})


@app.get("/site.json", include_in_schema=False)
def site():
    return FileResponse(WEB / "site.json", headers={"Cache-Control": "public, max-age=0, s-maxage=600"})


@app.post("/api/score")
def score_headline(headline: Headline):
    """Mood of any headline, with the words that moved it."""
    return score(headline.text)


@app.get("/api/live/{symbol}")
def live(symbol: str, response: Response):
    """This week's headlines for one company, scored now. Cached for 30 minutes."""
    if symbol not in COMPANIES:
        raise HTTPException(404, "Unknown company")
    try:
        found = latest(symbol)
    except Exception as e:
        raise HTTPException(502, "The news feed is not answering right now") from e
    response.headers["Cache-Control"] = "public, max-age=0, s-maxage=1800, stale-while-revalidate=3600"
    scored = [{**h, "mood": round(score(h["title"])["mood"], 3)} for h in found]
    return {"symbol": symbol, "count": len(scored),
            "mood": round(sum(h["mood"] for h in scored) / len(scored), 3) if scored else None,
            "headlines": scored[:12]}

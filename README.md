# News Mood Tracker

**Does the mood of company news say anything about tomorrow's share price?**

**Live site:** https://news-mood-tracker.vercel.app

I scored the mood of 15,305 headlines about 20 large Indian companies (October to December 2026) and tested them against daily share prices. The site is laid out like a newsletter, scores this week's headlines live, and lets you try any headline yourself.

## What I found

| Returns compared with mood | Average daily rank correlation | 95% range | Shuffle test |
|---|---|---|---|
| In the days around the news | **+0.18** | +0.13 to +0.23 | p < 0.001 |
| The next day | **+0.04** | -0.02 to +0.09 | p = 0.20 |

News mood matches moves that are happening or have already happened. For the next day, I found no reliable link. A small one is still possible, because three months is a short test.

## How it works

1. `collect.py` downloads Google News feeds and Yahoo Finance daily prices.
2. `train.py` trains a TF-IDF and logistic regression model on 9,259 finance tweets labelled negative, positive or neutral, then saves it as JSON.
3. `analyse.py` scores the headlines and runs the price test.
4. `app.py` serves the site and a small API. Scoring is plain Python, so the live site needs only FastAPI.

### Keeping the test fair

- **No news from the future.** 84% of the headlines carry a date but no time. I treat each of those as appearing at the latest possible moment, and only count returns after the next market close.
- **Compared with the other companies.** Returns are measured against the average of all 20, so a rising market doesn't look like skill.
- **Planned first.** I chose the main test before seeing any result.

## How good is the mood model?

| Tested on | Accuracy | Always guessing the most common label | Macro F1 |
|---|---|---|---|
| 2,241 tweets it had not seen | 81% | 66% | 0.74 |
| 120 Indian headlines | 65% | 48% | 0.60 |

It is clearly weaker on Indian headlines, because it learned from tweets that are mostly about US shares. An AI assistant (Claude) labelled the 120 headlines before seeing the model's scores, so treat that row as a rough check.

## Limits

- It covers 20 companies over three months. Google News returns at most 100 headlines per search, so busy weeks are incomplete.
- It reads headlines only. It misses sarcasm, context and detail.
- It ignores trading costs. This is a learning project, not investment advice.

## Run it

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt -r requirements-dev.txt
.venv\Scripts\python -m uvicorn app:app
```

Then open http://localhost:8000. Run the tests with `.venv\Scripts\python -m pytest`.

To repeat the analysis:

```
python collect.py 2026-10-01 2026-12-31
python train.py
python analyse.py
python build_site.py
```

`train.py` needs the tweet files saved as `data/raw/tweets/train.csv` and `valid.csv`. Raw headlines are not in this repository because they belong to their publishers.

To deploy, import the repository in Vercel. It finds `app.py` on its own, and no settings or keys are needed.

## Sources

- Training data: [twitter-financial-news-sentiment](https://huggingface.co/datasets/zeroshot/twitter-financial-news-sentiment) (MIT licence)
- Headlines: Google News. Prices: Yahoo Finance.

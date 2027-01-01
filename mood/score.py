"""Score a headline's mood in plain Python, so the live site needs no machine learning libraries.

Training uses the same `terms` function, so words are split identically in both places.
"""

import json
import math
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

LABELS = ["negative", "positive", "neutral"]  # order used by the training data
MODEL = Path(__file__).parent / "model.json"


def terms(text):
    """Lower-case words and pairs of neighbouring words, without links, tickers or numbers."""
    text = re.sub(r"https?://\S+|[$@#]\w+", " ", text.lower().replace("’", "'"))
    words = re.findall(r"[a-z][a-z&'-]*[a-z]", text)
    return words + [f"{a} {b}" for a, b in zip(words, words[1:])]


@lru_cache
def load():
    return json.loads(MODEL.read_text(encoding="utf-8"))


def score(text, model=None):
    """Mood from -1 (negative) to 1 (positive), the class chances and the words that mattered."""
    m = model or load()
    counts = Counter(t for t in terms(text) if t in m["terms"])
    x = {t: (1 + math.log(n)) * m["terms"][t][0] for t, n in counts.items()}
    norm = math.sqrt(sum(v * v for v in x.values())) or 1.0
    z = list(m["intercept"])
    pull = {}
    for t, v in x.items():
        w = m["terms"][t][1:]
        for k in range(3):
            z[k] += v / norm * w[k]
        pull[t] = v / norm * (w[1] - w[0])
    top = max(z)
    e = [math.exp(v - top) for v in z]
    p = [v / sum(e) for v in e]
    words = sorted(pull.items(), key=lambda kv: -abs(kv[1]))
    return {
        "mood": p[1] - p[0],
        "label": LABELS[p.index(max(p))],
        "chances": dict(zip(LABELS, p)),
        "words": [{"word": t, "pull": v} for t, v in words[:6] if abs(v) > 0.05],
    }

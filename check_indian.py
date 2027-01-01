"""How well does a model trained on US finance tweets read Indian headlines?

The 120 headlines were drawn evenly across companies and labelled by Claude (an AI) from the
text alone, before seeing the model's scores. Run: python check_indian.py
"""

import json
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

from mood.score import LABELS, score

ROOT = Path(__file__).parent
NEGATIVE = {1, 9, 10, 13, 16, 19, 24, 25, 33, 44, 46, 47, 48, 50, 53, 54, 61, 62, 64, 66, 77, 79, 81, 85, 91, 94, 109, 110, 117, 119}
POSITIVE = {0, 3, 6, 14, 18, 21, 23, 29, 35, 38, 39, 42, 43, 63, 67, 70, 71, 73, 82, 84, 86, 90, 93, 97, 98, 101, 102, 104, 107, 108, 111, 118}


def main():
    d = pd.read_csv(ROOT / "data" / "raw" / "to_label.csv")
    d["label"] = ["negative" if n in NEGATIVE else "positive" if n in POSITIVE else "neutral" for n in d["n"]]
    scored = [score(t) for t in d["title"]]
    d["model"], d["mood"] = [s["label"] for s in scored], [s["mood"] for s in scored]
    pairs = [(a, b) for a in d.loc[d["label"] == "positive", "mood"] for b in d.loc[d["label"] == "negative", "mood"]]
    report = {
        "headlines": len(d), "accuracy": float(accuracy_score(d["label"], d["model"])),
        "most_common_accuracy": float(d["label"].value_counts(normalize=True).max()),
        "macro_f1": float(f1_score(d["label"], d["model"], average="macro")),
        "opposite": int(((d["label"] != "neutral") & (d["model"] != "neutral") & (d["label"] != d["model"])).sum()),
        "positive_scored_above_negative": sum(a > b for a, b in pairs) / len(pairs),
        "average_mood": {k: round(float(v), 3) for k, v in d.groupby("label")["mood"].mean().items()},
    }
    (ROOT / "data" / "indian_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(pd.crosstab(d["label"], d["model"]).reindex(LABELS))


if __name__ == "__main__":
    main()

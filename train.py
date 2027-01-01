"""Train the mood model on labelled finance tweets and save it as a small JSON file.

Run: python train.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import make_pipeline

from mood.score import LABELS, MODEL, score, terms

ROOT = Path(__file__).parent
TWEETS = ROOT / "data" / "raw" / "tweets"


def main():
    train, valid = (pd.read_csv(TWEETS / f"{n}.csv").dropna() for n in ("train", "valid"))
    key = lambda d: d["text"].map(lambda t: " ".join(terms(t)))
    train, valid = train.assign(key=key(train)).drop_duplicates("key"), valid.assign(key=key(valid)).drop_duplicates("key")
    # The same story is often tweeted twice, so remove anything the model would have already seen.
    before = len(valid)
    valid = valid[~valid["key"].isin(train["key"])]

    pipe = make_pipeline(TfidfVectorizer(analyzer=terms, sublinear_tf=True, min_df=3),
                         LogisticRegression(max_iter=2000, class_weight="balanced"))
    search = GridSearchCV(pipe, {"logisticregression__alpha": [1, 1 / 3, 0.1]}, scoring="f1_macro",
                          cv=StratifiedKFold(4, shuffle=True, random_state=7), n_jobs=2)
    search.fit(train["text"], train["label"])
    vec, clf = search.best_estimator_.steps[0][1], search.best_estimator_.steps[1][1]
    pred = search.predict(valid["text"])
    y = valid["label"].to_numpy()

    model = {"intercept": [round(float(v), 5) for v in clf.intercept_],
             "terms": {t: [round(float(vec.idf_[i]), 4)] + [round(float(w), 4) for w in clf.coef_[:, i]]
                       for t, i in vec.vocabulary_.items()}}
    MODEL.write_text(json.dumps(model, separators=(",", ":")), encoding="utf-8")
    mine = np.array([LABELS.index(score(t, model)["label"]) for t in valid["text"]])

    report = {
        "train": len(train), "valid": len(valid), "valid_removed_as_repeats": before - len(valid),
        "alpha": search.best_params_["logisticregression__alpha"], "cv_macro_f1": float(search.best_score_),
        "accuracy": float(accuracy_score(y, pred)), "macro_f1": float(f1_score(y, pred, average="macro")),
        "always_neutral_accuracy": float((y == 2).mean()),
        "always_neutral_macro_f1": float(f1_score(y, np.full(len(y), 2), average="macro")),
        "f1": dict(zip(LABELS, map(float, f1_score(y, pred, average=None)))),
        "confusion": confusion_matrix(y, pred).tolist(),
        "plain_python_agrees": float((mine == pred).mean()),
        "terms": len(model["terms"]), "model_kb": round(MODEL.stat().st_size / 1024),
    }
    (ROOT / "data" / "model_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

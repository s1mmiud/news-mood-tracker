import numpy as np
import pandas as pd
import pytest

from analyse import daily_table, known_by, rank_test
from mood.companies import COMPANIES
from mood.score import score, terms

IST = "Asia/Kolkata"


def test_terms_drop_links_tickers_and_numbers():
    assert terms("$INFY Infosys gains 5% https://t.co/x") == ["infosys", "gains", "infosys gains"]


def test_score_direction_and_range():
    good, bad = score("Shares surge after strong profit beat"), score("Shares plunge as profit misses estimates")
    assert good["mood"] > 0.3 and bad["mood"] < -0.3
    assert sum(good["chances"].values()) == pytest.approx(1)


def test_score_handles_empty_and_unknown_text():
    assert -1 <= score("")["mood"] <= 1 and score("zzqx")["words"] == []


def test_date_only_headlines_are_treated_as_a_day_later():
    assert known_by(pd.Timestamp("2026-10-09 07:00", tz="UTC")) == pd.Timestamp("2026-10-10 07:00", tz="UTC")
    exact = pd.Timestamp("2026-10-09 07:12:30", tz="UTC")
    assert known_by(exact) == exact


def prices():
    days = pd.date_range("2026-10-05", periods=5, tz=IST)
    return pd.DataFrame({"A": [100, 100, 100, 110, 110.0], "B": [100, 100, 100, 100, 100.0]}, index=days)


def headline(when):
    return pd.DataFrame({"symbol": ["A"], "mood": [1.0], "known_by": [pd.Timestamp(when, tz=IST).tz_convert("UTC")]})


def test_only_returns_after_the_news_are_used():
    before = daily_table(headline("2026-10-07 15:00"), prices()).iloc[0]
    assert before["day"].day == 7 and before["after"] == pytest.approx(0.05)
    late = daily_table(headline("2026-10-07 15:31"), prices()).iloc[0]  # after the close, so the jump is already missed
    assert late["day"].day == 8 and late["after"] == pytest.approx(0)


def fake_table(link, seed=0):
    rng = np.random.default_rng(seed)
    rows = [(d, m, link * m + rng.normal()) for d in range(60) for m in rng.normal(size=20)]
    return pd.DataFrame(rows, columns=["day", "mood", "after"])


def test_rank_test_finds_a_real_link_and_not_a_missing_one():
    assert rank_test(fake_table(0.5), "after", n=500)["p_value"] < 0.01
    assert rank_test(fake_table(0), "after", n=500)["p_value"] > 0.05


def test_company_patterns_avoid_lookalikes():
    import re
    assert not re.search(COMPANIES["SBIN"][2], "SBI Life profit rises") and re.search(COMPANIES["SBIN"][2], "SBI profit rises")
    assert not re.search(COMPANIES["TITAN"][2], "Titan submarine report") and re.search(COMPANIES["TITAN"][2], "Titan shares fall")

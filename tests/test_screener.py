from pathlib import Path

import pytest

import json
import re

from graham_screener import parse_br_number, parse_table, render_html, score

FIXTURE = Path(__file__).parent / "fixtures" / "resultado_sample.html"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("41,78", 41.78),
        ("8,72%", 8.72),
        ("504.698.000.000,00", 504698000000.0),
        ("-290.863.000,00", -290863000.0),
        ("-1,75%", -1.75),
        ("0,000", 0.0),
        ("-", None),
        ("", None),
    ],
)
def test_parse_br_number(text, expected):
    if expected is None:
        assert parse_br_number(text) is None
    else:
        assert parse_br_number(text) == pytest.approx(expected)


def test_parse_table_reads_columns_by_header_name():
    stocks = {s["ticker"]: s for s in parse_table(FIXTURE.read_bytes())}
    assert set(stocks) == {"PETR4", "MNSA4", "CLAN3"}
    petr = stocks["PETR4"]
    assert petr["price"] == pytest.approx(41.78)
    assert petr["pl"] == pytest.approx(3.83)
    assert petr["dy"] == pytest.approx(8.72)
    assert petr["current_ratio"] == pytest.approx(0.90)
    assert petr["roe"] == pytest.approx(27.82)
    assert petr["equity"] == pytest.approx(504698000000.0)
    assert petr["net_debt_equity"] == pytest.approx(0.59)
    assert petr["revenue_growth_5y"] == pytest.approx(-1.75)


def test_parse_table_fails_loudly_when_a_column_is_missing():
    html = FIXTURE.read_bytes().replace("Liq. Corr.".encode("iso-8859-1"), b"Something")
    with pytest.raises(ValueError, match="Liq. Corr."):
        parse_table(html)


def _stock(**overrides):
    base = dict(
        equity=3e9,  # > 2 bi
        current_ratio=1.6,  # > 1.5
        roe=21.0,  # > 20 %
        net_debt_equity=0.4,  # < 0.5
        revenue_growth_5y=6.0,  # > 5 %
        pvp=1.5,  # 0 < P/VP < 2
        pl=10.0,  # 0 < P/L < 15
        dy=3.0,  # > 2.5 %
    )
    base.update(overrides)
    return base


def test_score_all_criteria_met_is_ten():
    assert score(_stock()) == 10.0


def test_score_none_met_is_zero():
    assert score(
        _stock(
            equity=1e9, current_ratio=1.0, roe=5.0, net_debt_equity=2.0,
            revenue_growth_5y=0.0, pvp=3.0, pl=20.0, dy=1.0,
        )
    ) == 0.0


def test_score_ignores_zero_or_negative_multiples():
    # P/L and P/VP of 0 or below mean missing data or a loss / negative equity.
    assert score(_stock(pl=0.0, pvp=-1.0)) == pytest.approx(7.5)


def test_score_counts_net_cash_as_low_debt_but_not_missing_zero():
    assert score(_stock(net_debt_equity=-0.3)) == 10.0
    assert score(_stock(net_debt_equity=0.0)) == pytest.approx(8.75)


def test_score_treats_missing_values_as_not_met():
    assert score(_stock(roe=None, dy=None)) == pytest.approx(7.5)


def test_render_html_embeds_data_with_passed_criteria():
    stocks = [{**_stock(ticker="ABCD3", roe=None), "score": 8.75}]
    html = render_html(stocks, "2026-12-06")
    assert "/*DATA*/" not in html
    data = json.loads(re.search(r"const DATA = (.*);\n", html).group(1))
    assert data["date"] == "2026-12-06"
    assert len(data["criteria"]) == 8
    assert data["stocks"][0]["passed"] == [True, True, False, True, True, True, True, True]

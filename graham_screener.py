#!/usr/bin/env python3
"""Score every Bovespa stock on 8 Graham-style criteria from Fundamentus.

Fetches the full table at fundamentus.com.br/resultado.php in one request,
reads each column by its header name, and writes a CSV sorted by score.
"""

import argparse
import csv
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

import lxml.html

URL = "https://www.fundamentus.com.br/resultado.php"
TEMPLATE = Path(__file__).with_name("report_template.html")

# Fundamentus header text -> field name. Columns are matched by name, not
# position, so a new or reordered column cannot shift values into wrong fields.
COLUMNS = {
    "Papel": "ticker",
    "Cotação": "price",
    "P/L": "pl",
    "P/VP": "pvp",
    "PSR": "psr",
    "Div.Yield": "dy",
    "P/Ativo": "p_assets",
    "P/Cap.Giro": "p_working_capital",
    "P/EBIT": "p_ebit",
    "P/Ativ Circ.Liq": "p_net_current_assets",
    "EV/EBIT": "ev_ebit",
    "EV/EBITDA": "ev_ebitda",
    "Mrg Bruta": "gross_margin",
    "Mrg Ebit": "ebit_margin",
    "Mrg. Líq.": "net_margin",
    "Liq. Corr.": "current_ratio",
    "ROIC": "roic",
    "ROE": "roe",
    "Liq.2meses": "liquidity_2m",
    "Patrim. Líq": "equity",
    "Dív.Líq/ Patrim.": "net_debt_equity",
    "Cresc. Rec.5a": "revenue_growth_5y",
}


def parse_br_number(text):
    """'1.234,56%' -> 1234.56; '-' or '' -> None (no data)."""
    if text.strip() in ("", "-"):
        return None
    return float(text.strip().rstrip("%").replace(".", "").replace(",", "."))


def fetch(url=URL):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def parse_table(html_bytes):
    doc = lxml.html.fromstring(html_bytes.decode("iso-8859-1"))
    table = doc.get_element_by_id("resultado")
    headers = [" ".join(th.text_content().split()) for th in table.xpath(".//thead//th")]
    missing = [h for h in COLUMNS if h not in headers]
    if missing:
        raise ValueError(f"Fundamentus table is missing columns: {missing}; found {headers}")

    stocks = []
    for tr in table.xpath("./tbody/tr"):
        cells = [td.text_content().strip() for td in tr.xpath("./td")]
        row = dict(zip(headers, cells))
        stock = {}
        for header, field in COLUMNS.items():
            stock[field] = row[header] if field == "ticker" else parse_br_number(row[header])
        stocks.append(stock)
    return stocks


# (label, test). Each met criterion is worth 10/8 points.
CRITERIA = [
    ("Patrimônio líquido > R$ 2 bi", lambda s: s["equity"] > 2e9),
    ("Liquidez corrente > 1,5", lambda s: s["current_ratio"] > 1.5),
    ("ROE > 20%", lambda s: s["roe"] > 20),
    # Net debt: negative means net cash, which passes. Exactly 0 is missing data.
    ("Dívida líquida/PL < 0,5", lambda s: s["net_debt_equity"] < 0.5 and s["net_debt_equity"] != 0),
    ("Crescimento da receita em 5 anos > 5%", lambda s: s["revenue_growth_5y"] > 5),
    ("P/VP entre 0 e 2", lambda s: 0 < s["pvp"] < 2),
    ("P/L entre 0 e 15", lambda s: 0 < s["pl"] < 15),
    ("Dividend yield > 2,5%", lambda s: s["dy"] > 2.5),
]


def _passes(test, stock):
    try:
        return test(stock)
    except TypeError:  # a needed value is None: no data, criterion not met
        return False


def passed_criteria(stock):
    return [_passes(test, stock) for _, test in CRITERIA]


def render_html(stocks, run_date):
    """Self-contained HTML report: the template with the data embedded as JSON."""
    data = {
        "date": run_date,
        "criteria": [label for label, _ in CRITERIA],
        "stocks": [{**s, "passed": passed_criteria(s)} for s in stocks],
    }
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/null", payload)


def score(stock):
    met = sum(1 for _, test in CRITERIA if _passes(test, stock))
    return met / len(CRITERIA) * 10


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    today = date.today().isoformat()
    parser.add_argument("-o", "--output", default=f"scores-{today}.csv")
    parser.add_argument("--html", default=f"scores-{today}.html",
                        help="HTML report path; pass an empty string to skip it")
    parser.add_argument("--min-liquidity", type=float, default=0.0,
                        help="drop stocks whose 2-month daily volume (R$) is not above this; "
                             "default 0 drops untraded tickers")
    parser.add_argument("--from-file", help="read a saved resultado.php instead of fetching")
    args = parser.parse_args(argv)

    html = open(args.from_file, "rb").read() if args.from_file else fetch()
    stocks = [s for s in parse_table(html) if (s["liquidity_2m"] or 0) > args.min_liquidity]
    for s in stocks:
        s["score"] = round(score(s), 2)
    stocks.sort(key=lambda s: (-s["score"], -(s["liquidity_2m"] or 0)))

    fields = ["ticker", "score"] + [f for f in COLUMNS.values() if f != "ticker"]
    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(stocks)

    print(f"Wrote {len(stocks)} stocks to {args.output}", file=sys.stderr)
    if args.html:
        Path(args.html).write_text(render_html(stocks, today), encoding="utf-8")
        print(f"Wrote report to {args.html}", file=sys.stderr)
    for s in stocks[:10]:
        print(f"{s['ticker']:<8} {s['score']:>5}", file=sys.stderr)


if __name__ == "__main__":
    main()

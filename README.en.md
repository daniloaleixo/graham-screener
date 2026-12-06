# graham-screener

[Português (BR)](README.md) · **English**

Scores every Bovespa stock from 0 to 10 on 8 Graham-style criteria, using the
screener table at [Fundamentus](https://www.fundamentus.com.br/resultado.php).
One request, no database, CSV out. Successor to the archived `bovespaStockRatings`.

## Run

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python graham_screener.py            # writes scores-YYYY-MM-DD.csv and .html
.venv/bin/python graham_screener.py --min-liquidity 1000000 -o out.csv
.venv/bin/python -m pytest -q
```

## Report

Each run also writes `scores-YYYY-MM-DD.html`, a self-contained page (data embedded,
no server) built from `report_template.html`. Open it in a browser to search, sort,
and filter by score and liquidity. Green cells pass their criterion.

## Criteria (each worth 1.25 points)

| Criterion | Rule |
| --- | --- |
| Equity | > R$2bi |
| Current ratio | > 1.5 |
| ROE | > 20% |
| Net debt / equity | < 0.5, net cash counts, exactly 0 is treated as missing |
| Revenue growth, 5 years | > 5% |
| P/VP | between 0 and 2 |
| P/L | between 0 and 15 |
| Dividend yield | > 2.5% |

Missing values (`-` on the site) fail their criterion. Tickers with no trading
volume in the last 2 months are dropped.

## Notes

- Columns are read by header name, and the run fails loudly if one is missing,
  so a Fundamentus layout change can't silently shift values into wrong fields.
- Fundamentus now publishes net debt / equity, where the old crawler used gross debt.
- Possible next step: 10-year history checks (no losses, EPS growth, unbroken
  dividends) from CVM open data at dados.cvm.gov.br.

## Support

If this project helps you, consider [buying me a coffee](https://buymeacoffee.com/daniloaleixo) ☕

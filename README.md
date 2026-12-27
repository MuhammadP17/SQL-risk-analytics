# SQL Risk Analytics

A Python and SQL pipeline that ingests ten years of stock market data, splits it into two portfolios, and checks its own output.

## What it does

The pipeline takes ten years of daily log returns for S&P 500 constituents, loads them into PostgreSQL, converts them to simple returns, and aggregates them into two equal-weighted portfolio return series:

- **Conventional:** all constituents with a full history (433 to 434 names on a given date)
- **Shariah:** the subset screened as Shariah-compliant (179 to 180 names)

The output is one row per date per portfolio: 5,134 rows across 2,567 trading dates, built from 1,114,074 individual stock-day returns.

## Data quality

The returns are adjusted for dividends and splits, but three artefacts survived that adjustment. Four rows were removed as a result, and every removal is logged in `etl/corrections.csv` with its reason.

## Testing

Two layers:

- **16 SQL assertions** covering nulls, grain uniqueness, constituent counts, dates and cardinality, universe labels, return bounds, coverage in both directions, and constituent-count agreement against the base tables.
- **Independent reconciliation:** three deliberately chosen dates recomputed in pandas directly from the raw CSV, then compared against the database view within a tolerance.

`Runner.py` runs both and exits non-zero on any failure. Every test was deliberately broken during development to confirm it can actually fail.

## How to run

You need Docker and Python 3.13.

1. Copy `.env.example` to `.env` and fill in your values.
2. `docker compose up -d`
3. `pip install -r requirements.txt`
4. Run in this order:
   - `python etl/Transform.py`
   - execute `sql/schema.sql` against the database
   - `python etl/Load.py`
   - execute `sql/portfolio.sql` against the database
   - `python etl/Runner.py` (this runs `Tests.sql` and `Reconcile.py` for you)

## Layout

```
├── etl/
│   ├── raw/
│   │   ├── TidalFG_Holdings_SPUS.csv
│   │   └── sp500_cleaned_returns_final.csv
│   ├── Load.py
│   ├── Reconcile.py
│   ├── Runner.py
│   ├── Transform.py
│   └── corrections.csv
├── sql/
│   ├── Tests.sql
│   ├── portfolio.sql
│   └── schema.sql
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── README.md
├── compose.yaml
└── requirements.txt
```

## Status

The ingest, portfolio views and test harness are complete. Outstanding is a comparison of two VaR window definitions, strictly trailing versus including the current day, to quantify look-ahead bias in backtest breach rates.

## Limitations

- **Equal-weighted, not cap-weighted.** The data carries no time-varying market caps.
- **Static compliance list.** The Shariah screen is a single snapshot, not a point-in-time history.
- **Survivorship bias.** Only stocks with a full ten-year history in the index are included.

## Data

Daily prices were pulled from the Alpaca API, and the holdings file is a snapshot of SPUS constituents. One thing to note: the returns CSV in this repo is not a raw Alpaca download. It is log returns that I computed and cleaned during my thesis work, with the artefact removals above applied on top. Pulling the same tickers from Alpaca today will not reproduce this file exactly.

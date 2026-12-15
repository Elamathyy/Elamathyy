# IntelliOps AI

Would a simple trend model forecast next week's sales better than repeating this week's numbers? Import a sales CSV to compare both approaches, inspect the leading products and download seven daily estimates.

## Run locally

Double-click **index.html** for the offline dashboard. Sample data, CSV import, weekly regression and forecast export run entirely in the browser. Use one record per line with unquoted ISO dates and whole rupees. For the Python API and SQLite analysis, follow the steps below.

From this directory with Python 3.11, create a virtual environment and activate it. On Windows PowerShell, run the following commands.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v
python -m uvicorn app:app
```

Open [the dashboard](http://127.0.0.1:8000) or [interactive API docs](http://127.0.0.1:8000/docs). The demo uses 120 synthetic days generated with seed 42.

## Try your data

Download **Sample CSV**, change a product's sales and import it again. The API accepts raw UTF-8 CSV up to 1 MB at `POST /analyse`.

```csv
date,product,revenue
2026-01-01,Audio,3200
2026-01-01,Displays,6100
```

The excerpt shows the required column order. Supply 35–3,650 consecutive dates, including zero-sales days. Use whole rupees from 0 to 1 billion per row. All rows count toward sales, so remove accidental duplicates before importing. A temporary SQLite database aggregates each request and closes after the query.

## Investigate the sample

1. **Overview** compares the latest 28 days with the preceding 28. Revenue reached ₹4,42,196, up 7.7%. Change the period to see whether the direction holds.
2. **Products** ranks the changes by absolute size. Displays rose from ₹2,02,990 to ₹2,14,772, contributing ₹11,782. This is an accounting breakdown. The data cannot tell us why demand changed. A missing product on a reported day counts as zero.
3. **Forecast lab** compares trend plus weekday effects against repeating last week. The sample selects regression and forecasts ₹1,15,119 over the next seven days.
4. **Scenarios** applies independent price and volume factors to that forecast. For a 10% discount, break-even unit growth is 1/0.9 − 1, or 11.11%. Try 11% and 12% to see the crossover. This tests assumptions, without inferring price elasticity or profit.

## Forecast evaluation

Each fold trains on a growing historical prefix of at least 21 days and predicts seven unseen dates. Up to eight non-overlapping weeks determine the winning model by mean absolute error in rupees per day. Ties favor the seasonal baseline. The last week is excluded from selection. The winner then uses all available observations for the next forecast.

| Synthetic demo · final week | Daily MAE |
| --- | ---: |
| Linear regression | ₹373.71 |
| Previous week | ₹659.43 |

The generated trend and weekend lift favor regression. A single final week says little about performance through promotions, holidays or structural changes. Test on your own orders before using estimates for planning.

## Architecture and tests

The offline page uses weekday centering to fit a common slope and seven intercepts. The API uses scikit-learn with weekday indicators and aggregates sales in SQLite. Floating-point rounding near half rupees can differ. Both paths discard uploaded records when the session or request ends.

Run `python -m unittest -v` for API and forecasting tests. For the offline browser checks, install Node.js, run `npm install --no-save playwright`, then `npx playwright install chromium` and `node browser-test.cjs`. Set `BROWSER_CHANNEL=chrome` to use an existing Chrome installation.

Keep the single-user API on localhost. There is no authentication or persistent storage.

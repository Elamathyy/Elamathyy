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

## Reading the comparison

The last seven dates are held out. Linear regression uses elapsed days and six weekly indicators. The seasonal baseline copies the preceding seven daily totals. Both are scored by mean absolute error in rupees. If regression wins, it is refitted on all dates. Predictions are rounded and clipped at zero.

| Synthetic demo | Daily MAE |
| --- | ---: |
| Linear regression | ₹373.71 |
| Previous week | ₹659.43 |

One week is a selection window, not an independent performance estimate. The demo includes a linear trend and weekend lift, which favor regression. Promotions and holidays are absent. A useful next experiment is rolling evaluation over multiple cutoffs on real orders.

This version is a local, single-user application without authentication. Keep it on localhost.

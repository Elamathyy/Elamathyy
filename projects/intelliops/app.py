"""Daily retail revenue analysis. Each request owns its dataset."""
import csv
import io
import random
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, Response
from sklearn.linear_model import LinearRegression

app = FastAPI(title="IntelliOps")


def sample():
    rng = random.Random(42)
    rows = ["date,product,revenue"]
    for i in range(120):
        day = date(2026, 1, 1) + timedelta(days=i)
        for product, base in zip(["Audio", "Displays", "Keyboards"], [3200, 6100, 1800]):
            sales = base + i * 12 + 1100 * (day.weekday() >= 5) + rng.randint(-650, 650)
            rows.append(f"{day},{product},{sales}")
    return "\n".join(rows)


def features(i):
    return [i] + [int(i % 7 == j) for j in range(6)]


def predict(values):
    x = [features(i) for i in range(len(values))]
    future = [features(len(values) + j) for j in range(7)]
    model = LinearRegression().fit(x, values)
    return [max(0, round(float(v))) for v in model.predict(future)]


def analyse(raw):
    rows = csv.DictReader(io.StringIO(raw), strict=True)
    if rows.fieldnames != ["date", "product", "revenue"]:
        raise ValueError("Use the header date,product,revenue in that order.")
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE sales(day TEXT, product TEXT, revenue INTEGER)")
        for row in rows:
            try:
                day = date.fromisoformat(row["date"])
                product = row["product"].strip()
                amount = int(row["revenue"])
                if (None in row or not 1 <= len(product) <= 80 or
                        not 0 <= amount <= 10**9 or day.isoformat() != row["date"]):
                    raise ValueError
            except (TypeError, AttributeError, ValueError):
                raise ValueError(f"Check the date, product and whole rupees on line {rows.line_num}.")
            db.execute("INSERT INTO sales VALUES (?, ?, ?)", (day.isoformat(), product, amount))
        daily = db.execute("SELECT day, SUM(revenue) FROM sales GROUP BY day ORDER BY day").fetchall()
        breakdown = db.execute("""
            SELECT day, product, SUM(revenue) FROM sales
            GROUP BY day, product ORDER BY day, product
        """).fetchall()
        products = db.execute("""
            SELECT product, SUM(revenue) AS total FROM sales
            GROUP BY product ORDER BY total DESC, product LIMIT 5
        """).fetchall()

    if not 35 <= len(daily) <= 3650:
        raise ValueError("Provide 35 to 3,650 days of sales.")
    end = date.fromisoformat(daily[-1][0])
    if (end - date.fromisoformat(daily[0][0])).days != len(daily) - 1 or end.year == 9999:
        raise ValueError("Use consecutive dates before year 9999. Include zero-sales days.")
    values = [v for _, v in daily]

    # Select on earlier weeks only. Keep the last week for an honest replay.
    folds = []
    for weeks in range(min(9, (len(values) - 21) // 7), 0, -1):
        cut = len(values) - weeks * 7
        train, actual = values[:cut], values[cut:cut + 7]

        def error(estimate):
            return sum(abs(a - b) for a, b in zip(actual, estimate))

        folds.append(dict(start=daily[cut][0], regression=error(predict(train)),
                          seasonal=error(train[-7:])))

    def score(key):
        return round(sum(f[key] for f in folds[:-1]) / (7 * (len(folds) - 1)), 2)

    regression, seasonal = score("regression"), score("seasonal")
    use_model = regression < seasonal
    forecast = predict(values) if use_model else values[-7:]
    return dict(folds=folds, breakdown=breakdown, daily=daily, products=products, total=sum(values),
                regression=regression, seasonal=seasonal,
                selected="Linear regression" if use_model else "Previous week",
                forecast=[((end + timedelta(days=i)).isoformat(), v)
                          for i, v in enumerate(forecast, 1)])


@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/sample.csv")
def download():
    return Response(sample(), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=sales.csv"})


@app.get("/demo")
def demo():
    return analyse(sample())


@app.post("/analyse")
async def upload(request: Request):
    from starlette.concurrency import run_in_threadpool

    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > 1_000_000:
            raise HTTPException(413, "CSV exceeds 1 MB.")
        data.extend(chunk)
    try:
        return await run_in_threadpool(analyse, data.decode("utf-8-sig"))
    except (ValueError, csv.Error) as exc:
        raise HTTPException(422, str(exc)) from exc

"""Rebuild the offline demand study with python benchmark.py [path/to/uci.zip]."""
import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen

from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

URL = "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
SHA = "b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401"


def read_series(raw):
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Dataset changed. Review schema and provenance first.")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        rows = list(csv.DictReader(io.StringIO(archive.read("day.csv").decode())))
    start = date(2011, 1, 1)
    if len(rows) != 731 or any(date.fromisoformat(row["dteday"]) != start + timedelta(days=i)
                               for i, row in enumerate(rows)):
        raise ValueError("Unexpected daily calendar")
    return [int(r["cnt"]) for r in rows], [int(r["holiday"]) for r in rows]


def features(history, holidays, i):
    # The closest observation is seven days old, even on forecast day seven.
    angle = 2 * math.pi * i / 365.25
    lags = [history[i - offset] for offset in (7, 14, 21, 28)]
    return [i, holidays[i], math.sin(angle), math.cos(angle),
            *[int(i % 7 == j) for j in range(6)], *lags,
            sum(history[i - 13:i - 6]) / 7]


def forecast(counts, holidays, cut):
    history = counts[:cut]
    model = make_pipeline(StandardScaler(), Ridge(alpha=10))
    model.fit([features(history, holidays, i) for i in range(28, cut)], history[28:])
    future = [features(history, holidays, i) for i in range(cut, cut + 7)]
    return [max(0, round(float(v))) for v in model.predict(future)]


def evaluate(counts, holidays):
    records = []
    for cut in range(len(counts) - 364, len(counts), 7):
        for i, estimate in enumerate(forecast(counts, holidays, cut), cut):
            day = date(2011, 1, 1) + timedelta(days=i)
            records.append([day.isoformat(), counts[i], counts[i - 7], estimate])
    return records


if __name__ == "__main__":
    raw = Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else urlopen(URL, timeout=30).read()
    records = evaluate(*read_series(raw))
    page = Path(__file__).with_name("index.html")
    prefix, rest = page.read_text(encoding="utf8").split('id="rides">')
    _, suffix = rest.split("</script>", 1)
    payload = json.dumps(records, separators=(",", ":"))
    page.write_text(prefix + 'id="rides">' + payload + "</script>" + suffix, encoding="utf8")
    for col in (2, 3):
        errors = [abs(r[1] - r[col]) for r in records]
        print(col, sum(errors) / len(errors), sum(errors) / sum(r[1] for r in records))
    print(max(records, key=lambda r: abs(r[1] - r[3])))

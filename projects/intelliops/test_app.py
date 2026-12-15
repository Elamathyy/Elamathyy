import unittest

from fastapi.testclient import TestClient
from app import app, analyse, sample

client = TestClient(app)


class SalesTests(unittest.TestCase):
    def test_sample_roundtrip(self):
        data = client.get("/sample.csv").content
        result = client.post("/analyse", content=data).json()
        self.assertEqual(result, client.get("/demo").json())
        self.assertEqual(result["total"], sum(x[1] for x in result["products"]))
        self.assertEqual(result["forecast"][0][0], "2026-05-01")

    def test_invalid(self):
        for data in ["bad", sample().replace("2026-01-03", "2026-01-02"),
                     sample() + "\n2026-05-01,Audio,-1"]:
            self.assertEqual(client.post("/analyse", content=data).status_code, 422)
        self.assertEqual(client.post("/analyse", content=b"x"*1000001).status_code, 413)

    def test_trend(self):
        days = [r[0] for r in analyse(sample())["daily"]]
        data = "date,product,revenue\n" + "\n".join(
            f"{day},A,{i}" for i, day in enumerate(days))
        result = analyse(data)
        self.assertEqual(result["regression"], 0)
        self.assertEqual(result["seasonal"], 7)
        self.assertEqual(result["forecast"][-1][1], 126)

    def test_tie(self):
        days = [r[0] for r in analyse(sample())["daily"]]
        result = analyse("date,product,revenue\n" + "\n".join(f"{d},A,0" for d in days))
        self.assertEqual(result["selected"], "Previous week")

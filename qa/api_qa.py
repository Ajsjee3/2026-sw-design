#!/usr/bin/env python3
"""Black-box HTTP regression suite for the local EasyTrade QA profile only."""
import argparse
import concurrent.futures
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen, build_opener, ProxyHandler
from urllib.parse import urlsplit
import uuid

BASE = "http://127.0.0.1:8081"
START_BALANCE = Decimal("10000000")
PRICE = Decimal("71000")
CODE = "005930"
PASSWORD = "qa-only-test-password"
# A loopback request must not be sent through a configured HTTP proxy.
OPENER = build_opener(ProxyHandler({}))


def call(method, path, payload=None, token=None):
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if token is not None:
        headers["Authorization"] = "Bearer " + token
    req = Request(BASE + path, data, headers, method=method)
    try:
        response = OPENER.open(req, timeout=15)
    except HTTPError as exc:
        response = exc
    with response:
        raw = response.read()
        try:
            body = json.loads(raw, parse_float=Decimal) if raw else None
        except ValueError:
            body = None
        return response.status, body


def register():
    email = f"qa-{uuid.uuid4().hex}@example.invalid"
    payload = {"name": "Local QA", "email": email, "password": PASSWORD, "nickname": "QA"}
    status, body = call("POST", "/api/auth/register", payload)
    if status != 200 or not isinstance(body, dict) or body.get("balance") != START_BALANCE:
        raise AssertionError(f"QA fixture creation: expected 200 + initial balance, got HTTP {status}")
    status, body = call("POST", "/api/auth/login", {"email": email, "password": PASSWORD})
    if status != 200 or not isinstance(body, dict) or not isinstance(body.get("token"), str):
        raise AssertionError(f"QA fixture login: expected 200 + token, got HTTP {status}")
    return email, body["token"], payload


class EasyTradeQA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, token, _ = register()
        status, stock = call("GET", f"/api/stocks/{CODE}", token=token)
        if status != 200 or stock.get("source") != "MOCK" or stock.get("price") != PRICE:
            raise AssertionError("Safety gate: mock QA fixture required. Stop before mock orders.")

    def request(self, method, path, expected=200, payload=None, token=None):
        status, body = call(method, path, payload, token)
        self.assertEqual(status, expected, f"{method} {path}: expected {expected}, got {status}")
        return body

    def trade(self, token, side, quantity, status=200, code=CODE):
        return self.request("POST", f"/api/trades/{side}", status,
                            {"stockCode": code, "quantity": quantity}, token)

    def portfolio(self, token):
        return self.request("GET", "/api/portfolio", token=token)

    def history(self, token):
        return self.request("GET", "/api/trades", token=token)

    def test_01_auth_requires_valid_token(self):
        self.request("GET", "/api/portfolio", 401)
        self.request("GET", "/api/portfolio", 401, token="invalid.token.value")

    def test_02_register_and_login(self):
        email, token, payload = register()
        self.request("POST", "/api/auth/register", 409, payload)
        self.request("POST", "/api/auth/register", 400, {**payload, "email": "invalid"})
        self.request("POST", "/api/auth/login", 401, {"email": email, "password": "wrong"})
        me = self.request("GET", "/api/auth/me", token=token)
        self.assertEqual(me["email"], email)
        self.assertNotIn("password", me)
        self.assertEqual(me["balance"], START_BALANCE)

    def test_03_quote_source_and_unknown_code(self):
        _, token, _ = register()
        quote = self.request("GET", f"/api/stocks/{CODE}", token=token)
        self.assertEqual((quote["source"], quote["price"]), ("MOCK", PRICE))
        searched = self.request("GET", "/api/stocks/search?query=005930", token=token)
        self.assertEqual(searched["code"], CODE)
        self.assertEqual(searched["source"], "MOCK")
        self.request("GET", "/api/stocks/search?query=", 400, token=token)
        self.request("GET", "/api/stocks/999999", 404, token=token)

    def test_04_unavailable_and_ranking(self):
        _, token, _ = register()
        rows = self.request("GET", "/api/stocks/market?query=373220", token=token)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["source"], "UNAVAILABLE")
        self.assertEqual(rows[0]["price"], 0)
        ranked = self.request("GET", "/api/stocks/ranking?type=falling&limit=100", token=token)
        self.assertGreater(len(ranked), 0)
        self.assertTrue(all(x["price"] > 0 and x["source"] == "MOCK" for x in ranked))
        self.assertEqual([x["changeRate"] for x in ranked], sorted(x["changeRate"] for x in ranked))

    def test_05_synthetic_chart_is_labeled(self):
        _, token, _ = register()
        chart = self.request("GET", f"/api/stocks/{CODE}/chart?period=1W", token=token)
        self.assertEqual(chart["source"], "SYNTHETIC")
        self.assertEqual(len(chart["points"]), 10)
        self.assertTrue(all(x["price"] > 0 for x in chart["points"]))
        self.request("GET", f"/api/stocks/{CODE}/chart?period=INVALID", 400, token=token)

    def test_06_buy_sell_and_accounting(self):
        _, token, _ = register()
        after_buy = self.trade(token, "buy", 10)
        self.assertEqual(after_buy["totalAmount"], PRICE * 10)
        self.trade(token, "buy", 2)
        p = self.portfolio(token)
        self.assertEqual(p["cashBalance"], START_BALANCE - PRICE * 12)
        self.assertEqual(p["holdings"][0]["quantity"], 12)
        self.assertEqual(p["holdings"][0]["averagePrice"], PRICE)
        self.assertEqual(p["holdings"][0]["currentValue"], PRICE * 12)
        self.assertEqual(p["holdings"][0]["profitLoss"], 0)
        self.assertEqual(p["holdings"][0]["profitRate"], 0)
        self.assertEqual(p["holdings"][0]["priceSource"], "MOCK")
        self.assertTrue(p["valuationComplete"])
        self.assertEqual(p["totalAsset"], START_BALANCE)
        self.trade(token, "sell", 5)
        self.assertEqual(self.portfolio(token)["holdings"][0]["quantity"], 7)
        self.trade(token, "sell", 7)
        p = self.portfolio(token)
        self.assertEqual(p["cashBalance"], START_BALANCE)
        self.assertEqual(p["holdings"], [])
        self.assertEqual(len(self.history(token)), 4)

    def test_07_bad_orders_are_atomic(self):
        _, token, _ = register()
        for quantity in (0, -1):
            self.trade(token, "buy", quantity, 400)
        self.trade(token, "buy", 10_000, 400)
        self.trade(token, "sell", 1, 400)
        self.trade(token, "buy", 1, 404, "999999")
        self.assertEqual(self.portfolio(token)["cashBalance"], START_BALANCE)
        self.assertEqual(self.history(token), [])
        self.trade(token, "buy", 2)
        before = self.portfolio(token)
        self.trade(token, "sell", 3, 400)
        self.assertEqual(self.portfolio(token), before)
        self.assertEqual(len(self.history(token)), 1)

    def test_08_account_and_watchlist_isolation(self):
        _, a, _ = register()
        _, b, _ = register()
        self.trade(a, "buy", 2)
        self.assertEqual(self.portfolio(b)["cashBalance"], START_BALANCE)
        self.assertEqual(self.portfolio(b)["holdings"], [])
        self.assertEqual(self.history(b), [])
        watched = self.request("POST", f"/api/watchlist/{CODE}", token=a)
        self.assertEqual(watched["source"], "MOCK")
        self.request("POST", f"/api/watchlist/{CODE}", token=a)
        self.assertEqual(len(self.request("GET", "/api/watchlist", token=a)), 1)
        self.assertEqual(self.request("GET", "/api/watchlist", token=b), [])
        self.request("DELETE", f"/api/watchlist/{CODE}", token=a)
        self.assertEqual(self.request("GET", "/api/watchlist", token=a), [])

    def test_09_concurrent_buy_cannot_overspend(self):
        _, token, _ = register()
        def buy(_):
            return call("POST", "/api/trades/buy", {"stockCode": CODE, "quantity": 100}, token)[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            statuses = list(pool.map(buy, range(2)))
        self.assertEqual(sorted(statuses), [200, 400])
        p = self.portfolio(token)
        self.assertEqual(p["cashBalance"], START_BALANCE - PRICE * 100)
        self.assertEqual(p["holdings"][0]["quantity"], 100)
        self.assertEqual(len(self.history(token)), 1)

    def test_10_concurrent_sell_cannot_overdraw(self):
        _, token, _ = register()
        self.trade(token, "buy", 5)
        def sell(_):
            return call("POST", "/api/trades/sell", {"stockCode": CODE, "quantity": 4}, token)[0]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            statuses = list(pool.map(sell, range(2)))
        self.assertEqual(sorted(statuses), [200, 400])
        p = self.portfolio(token)
        self.assertEqual(p["cashBalance"], START_BALANCE - PRICE)
        self.assertEqual(p["holdings"][0]["quantity"], 1)
        self.assertEqual(len(self.history(token)), 2)


class ReportingResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rows = []
        self.started = {}

    def startTest(self, test):
        self.started[test.id()] = time.monotonic()
        super().startTest(test)

    def record(self, test, status, detail=""):
        self.rows.append({"test": test.id(), "status": status,
                          "duration_s": round(time.monotonic() - self.started.get(test.id(), time.monotonic()), 3),
                          "detail": detail})

    def addSuccess(self, test):
        super().addSuccess(test)
        self.record(test, "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.record(test, "FAIL", str(err[1]))

    def addError(self, test, err):
        super().addError(test, err)
        self.record(test, "ERROR", str(err[1]))


def main():
    global BASE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=BASE)
    parser.add_argument("--report", type=Path, default=Path("qa/results/report.json"))
    args = parser.parse_args()
    parsed = urlsplit(args.base_url)
    if parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or parsed.port is None or parsed.path not in ("", "/") or parsed.netloc != f"127.0.0.1:{parsed.port}" or parsed.query or parsed.fragment:
        parser.error("Only http://127.0.0.1:<port> is allowed; use an isolated QA profile, never a deployed server.")
    BASE = args.base_url.rstrip("/")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(EasyTradeQA)
    result = unittest.TextTestRunner(verbosity=2, resultclass=ReportingResult).run(suite)
    report = {"executed_at_utc": datetime.now(timezone.utc).isoformat(), "profile": "local QA mock/H2",
              "tests_run": result.testsRun, "passed": sum(row["status"] == "PASS" for row in result.rows),
              "failures": len(result.failures), "errors": len(result.errors), "successful": result.wasSuccessful(),
              "cases": result.rows}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Report: {args.report}")
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())

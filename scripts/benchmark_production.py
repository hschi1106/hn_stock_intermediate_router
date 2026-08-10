from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from connect import RequestHandler, RouterHTTPServer, load_dotenv_if_available
from huanan import HuananRouter
from huanan_protocol import broker_quantity_unit


class QuietRequestHandler(RequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        return


def milliseconds(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 3)


class Benchmark:
    def __init__(self, router: HuananRouter, base_url: str):
        self.router = router
        self.base_url = base_url
        self.results: list[dict[str, Any]] = []

    def request(
        self,
        name: str,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
        expected_statuses: tuple[int, ...] = (200,),
    ) -> dict[str, Any]:
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = Request(
            self.base_url + path,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"} if data is not None else {},
        )
        started = time.perf_counter()
        try:
            with urlopen(request, timeout=65) as response:
                payload = json.loads(response.read().decode("utf-8"))
                status = response.status
        except HTTPError as exc:
            payload = json.loads(exc.read().decode("utf-8"))
            status = exc.code
        result = {
            "name": name,
            "method": method,
            "path": path,
            "http_status": status,
            "passed": status in expected_statuses,
            "request_ms": milliseconds(started),
            "payload": payload,
        }
        self.results.append(result)
        return result

    def asynchronous(
        self,
        name: str,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
        timeout_ms: int = 30000,
    ) -> dict[str, Any]:
        started = time.perf_counter()
        request_result = self.request(name, method, path, body)
        payload = request_result["payload"]
        if isinstance(payload, dict) and "event_id" in payload:
            request_result["callback_ms"] = request_result["request_ms"]
            request_result["callback"] = summarize_callback(payload)
            request_result.pop("payload", None)
            return request_result

        cookie = str(payload.get("cookie", "")) if isinstance(payload, dict) else ""
        callback_summary: dict[str, Any] | None = None
        if cookie:
            callback = self.request(
                name + ":callback",
                "GET",
                f"/responses/{cookie}?{urlencode({'wait_ms': timeout_ms})}",
            )
            callback_summary = summarize_callback(callback["payload"])
            callback.pop("payload", None)
        request_result["callback_ms"] = milliseconds(started) if callback_summary else None
        request_result["callback"] = callback_summary
        request_result.pop("payload", None)
        return request_result


def summarize_callback(payload: dict[str, Any]) -> dict[str, Any]:
    metadata = payload.get("metadata", {})
    records = payload.get("records", [])
    summary: dict[str, Any] = {
        "event_id": payload.get("event_id"),
        "rc": metadata.get("rc"),
        "err": metadata.get("err"),
        "msg": metadata.get("msg"),
        "record_count": len(records),
    }
    position = next((record for record in records if record.get("F1") == "067397"), None)
    if position:
        summary["position_067397"] = {
            "previous": position.get("F2"),
            "current": position.get("F3"),
        }
    return summary


def order_notional(price: Decimal, qty: int, trade_type: int) -> Decimal:
    multiplier = 1 if broker_quantity_unit(trade_type) == "shares" else 1000
    return price * qty * multiplier


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark all Hua Nan router production APIs.")
    parser.add_argument("--confirm-production-orders", action="store_true")
    parser.add_argument("--symbol")
    parser.add_argument("--side", choices=("BUY", "SELL"))
    parser.add_argument("--qty", type=int)
    parser.add_argument("--price", type=Decimal)
    parser.add_argument("--modify-price", type=Decimal)
    parser.add_argument("--trade-date", type=int)
    parser.add_argument("--trade-type", type=int, choices=(0, 1, 2, 5, 7), default=7)
    parser.add_argument("--max-notional", type=Decimal)
    parser.add_argument("--iterations", type=int, default=5)
    return parser.parse_args()


def validate_order_args(args: argparse.Namespace) -> None:
    if args.iterations < 1 or args.iterations > 20:
        raise SystemExit("iterations must be between 1 and 20")
    if not args.confirm_production_orders:
        return
    required = ("symbol", "side", "qty", "price", "modify_price", "trade_date", "max_notional")
    missing = [name for name in required if getattr(args, name) is None]
    if missing:
        raise SystemExit("Production order testing requires: " + ", ".join(missing))
    if args.qty <= 0 or args.price <= 0 or args.modify_price <= 0 or args.max_notional <= 0:
        raise SystemExit("qty, price, modify-price, and max-notional must be positive")
    exposure = order_notional(args.price, args.qty, args.trade_type)
    if exposure > args.max_notional:
        raise SystemExit(f"Order notional {exposure} exceeds --max-notional {args.max_notional}")


def percentile(values: list[float], percentage: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, int((len(ordered) * percentage + 0.999999) - 1)))
    return ordered[index]


def aggregate_results(results: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for result in results:
        grouped[result["name"]].append(result)
    aggregate: dict[str, Any] = {}
    for name, entries in grouped.items():
        request_values = [entry["request_ms"] for entry in entries]
        callback_values = [entry["callback_ms"] for entry in entries if entry.get("callback_ms") is not None]
        item: dict[str, Any] = {
            "samples": len(entries),
            "request_ms": {
                "min": min(request_values),
                "median": round(percentile(request_values, 0.5), 3),
                "p95": round(percentile(request_values, 0.95), 3),
                "max": max(request_values),
            },
        }
        if callback_values:
            item["callback_ms"] = {
                "min": min(callback_values),
                "median": round(percentile(callback_values, 0.5), 3),
                "p95": round(percentile(callback_values, 0.95), 3),
                "max": max(callback_values),
            }
        aggregate[name] = item
    return aggregate


def run_order_flow(benchmark: Benchmark, args: argparse.Namespace) -> None:
    create = benchmark.asynchronous(
        "POST /orders/create",
        "POST",
        "/orders/create",
        {
            "action": args.side,
            "symbol": args.symbol,
            "qty": args.qty,
            "price": str(args.price),
            "price_type": "LMT",
            "time_in_force": "ROD",
            "trade_type": args.trade_type,
            "order_type": "CASH",
            "trade_date": args.trade_date,
        },
    )
    order_id = next(reversed(benchmark.router.orders), "")
    order = benchmark.router.orders.get(order_id, {})
    if order.get("status") != "accepted" or not (order.get("OID") or order.get("OrderNo")):
        raise RuntimeError(f"Production test order was not accepted: {create.get('callback')}")

    try:
        benchmark.asynchronous(
            "POST /orders/modify",
            "POST",
            "/orders/modify",
            {"order_id": order_id, "price": str(args.modify_price), "price_type": "LMT"},
        )
        if benchmark.router.orders[order_id].get("status") != "modified":
            raise RuntimeError("Production test order modify callback did not confirm success")
    finally:
        benchmark.asynchronous(
            "POST /orders/cancel",
            "POST",
            "/orders/cancel",
            {"order_id": order_id, "cancel_qty": 0},
        )
        if benchmark.router.orders[order_id].get("status") != "cancelled":
            raise RuntimeError("CRITICAL: production test order cancel callback did not confirm success")
    benchmark.asynchronous("GET /account/orders after cancel", "GET", "/account/orders?force_query=1")
    current = benchmark.router.orders[order_id].get("QCurrent")
    if current not in (None, 0):
        raise RuntimeError(f"CRITICAL: cancelled order still reports QCurrent={current}")


def main() -> int:
    args = parse_args()
    validate_order_args(args)
    load_dotenv_if_available()
    router = HuananRouter.from_env()
    router.log_callbacks = False
    server: RouterHTTPServer | None = None
    thread: threading.Thread | None = None
    report: dict[str, Any] = {"environment": "production", "orders_enabled": args.confirm_production_orders}
    try:
        started = time.perf_counter()
        router.startup()
        report["startup_ms"] = milliseconds(started)
        server = RouterHTTPServer(("127.0.0.1", 0), QuietRequestHandler, router)
        base_url = f"http://127.0.0.1:{server.server_port}"
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        benchmark = Benchmark(router, base_url)

        for name, path, body, expected in (
            (
                "POST /orders/create validation",
                "/orders/create",
                {"action": "BUY", "symbol": "067397", "qty": 0, "price": "0.01", "price_type": "LMT"},
                (400,),
            ),
            ("POST /orders/modify validation", "/orders/modify", {"order_id": "does-not-exist", "price": "1"}, (404,)),
            ("POST /orders/cancel validation", "/orders/cancel", {"order_id": "does-not-exist"}, (404,)),
        ):
            validation = benchmark.request(name, "POST", path, body, expected)
            validation.pop("payload", None)

        for _ in range(args.iterations):
            health = benchmark.request("GET /health", "GET", "/health")
            health.pop("payload", None)
            benchmark.asynchronous("GET /account/orders", "GET", "/account/orders?force_query=1")
            benchmark.asynchronous("GET /account/trades", "GET", "/account/trades?force_query=1")
            benchmark.asynchronous("GET /account/positions", "GET", "/account/positions?force_query=1")
            for api, params in (
                ("eQuota", "P0=067397"),
                ("eRTQuota", "P0=067397"),
                ("eRtPosition", "P0=0"),
                ("eUnGains", "p0=1&p1=1&p2="),
            ):
                benchmark.asynchronous(
                    f"POST /account/query-data {api}",
                    "POST",
                    "/account/query-data",
                    {"api": api, "params": params},
                )
        if args.confirm_production_orders:
            run_order_flow(benchmark, args)

        report["results"] = benchmark.results
        report["aggregate"] = aggregate_results(benchmark.results)
        report["all_tests_passed"] = all(item["passed"] for item in benchmark.results)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        if thread is not None:
            thread.join(timeout=3)
        router.shutdown()


if __name__ == "__main__":
    raise SystemExit(main())

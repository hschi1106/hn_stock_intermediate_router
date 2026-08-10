from __future__ import annotations

import json
import signal
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any
from urllib.parse import parse_qs, urlparse

from huanan import HuananError, HuananRouter


def load_dotenv_if_available() -> None:
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()


class RouterHTTPServer(HTTPServer):
    def __init__(self, server_address: tuple[str, int], handler: type[BaseHTTPRequestHandler], router: HuananRouter):
        super().__init__(server_address, handler)
        self.router = router
        self.timeout = 0.25
        self.running = True


class RequestHandler(BaseHTTPRequestHandler):
    server: RouterHTTPServer

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stdout.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler name
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler name
        self._dispatch("POST")

    def _dispatch(self, method: str) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query)

        try:
            if method == "GET" and path == "/health":
                self._send_json(200, self.server.router.health())
                return

            if method == "GET" and path.startswith("/responses/"):
                cookie = path.removeprefix("/responses/")
                if not cookie:
                    raise HuananError("cookie is required", 400)
                wait_ms = _query_int(query, "wait_ms", 0)
                if wait_ms < 0 or wait_ms > 60000:
                    raise HuananError("wait_ms must be between 0 and 60000", 400)
                event = self.server.router.wait_for_response(cookie, wait_ms / 1000)
                self._send_json(200 if event else 202, event or {"cookie": cookie, "status": "pending"})
                return

            if method == "GET" and path == "/account/orders":
                self._send_json(
                    200,
                    self.server.router.query_orders(
                        _query_int(query, "force_query", 0),
                        _query_str(query, "account_id", ""),
                        _query_int(query, "wait_ms", 30000),
                    ),
                )
                return

            if method == "GET" and path == "/account/trades":
                self._send_json(
                    200,
                    self.server.router.query_trades(
                        _query_int(query, "force_query", 0),
                        _query_str(query, "account_id", ""),
                        _query_int(query, "wait_ms", 30000),
                    ),
                )
                return

            if method == "GET" and path == "/account/positions":
                self._send_json(
                    200,
                    self.server.router.query_positions(
                        _query_int(query, "force_query", 0),
                        _query_str(query, "account_id", ""),
                        _query_int(query, "wait_ms", 30000),
                    ),
                )
                return

            if method == "POST" and path == "/orders/create":
                self._send_json(200, self.server.router.create_order(self._read_json()))
                return

            if method == "POST" and path == "/orders/cancel":
                self._send_json(200, self.server.router.cancel_order(self._read_json()))
                return

            if method == "POST" and path == "/orders/modify":
                self._send_json(200, self.server.router.modify_order(self._read_json()))
                return

            if method == "POST" and path == "/account/query-data":
                self._send_json(200, self.server.router.query_data(self._read_json()))
                return

            self._send_json(404, {"error": f"route not found: {method} {path}"})
        except HuananError as exc:
            self._send_json(exc.status_code, {"error": str(exc)})
        except json.JSONDecodeError as exc:
            self._send_json(400, {"error": f"invalid JSON body: {exc}"})
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body)
        if not isinstance(data, dict):
            raise HuananError("JSON body must be an object", 400)
        return data

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def _query_str(query: dict[str, list[str]], name: str, default: str) -> str:
    values = query.get(name)
    return values[0] if values else default


def _query_int(query: dict[str, list[str]], name: str, default: int) -> int:
    value = _query_str(query, name, str(default))
    try:
        return int(value)
    except ValueError:
        raise HuananError(f"{name} must be an integer", 400)


def run() -> int:
    load_dotenv_if_available()
    router = HuananRouter.from_env()
    server: RouterHTTPServer | None = None
    force_stop = False

    try:
        print("[startup] initializing Huanan COM TradeApp")
        router.startup()
        server = RouterHTTPServer(("127.0.0.1", router.port), RequestHandler, router)

        def stop(_signum: int, _frame: Any) -> None:
            nonlocal force_stop
            force_stop = True
            server.running = False
            router.force_terminate()
            raise KeyboardInterrupt

        signal.signal(signal.SIGINT, stop)
        signal.signal(signal.SIGTERM, stop)

        print(f"[startup] REST server listening on http://127.0.0.1:{router.port}")
        while server.running:
            server.handle_request()
            router.pump_messages()
        return 0
    except KeyboardInterrupt:
        return 0
    except Exception as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1
    finally:
        if server is not None:
            server.server_close()
        if force_stop:
            router.force_terminate()
        else:
            router.shutdown()
        print("[shutdown] Huanan router stopped")


if __name__ == "__main__":
    raise SystemExit(run())

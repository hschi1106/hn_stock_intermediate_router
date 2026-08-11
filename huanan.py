from __future__ import annotations

import datetime as _dt
import os
import re
import threading
import time as _time
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any

from huanan_protocol import (
    ACTION_TO_BS,
    EVENT_NAMES,
    ORDER_TYPE_TO_OT,
    PAY_TYPE_TO_VALUE,
    PRICE_TYPE_TO_PT,
    TIME_IN_FORCE_TO_COND,
    TRADE_TYPE_TO_TT,
    broker_quantity_unit,
    enum_value,
    normalize_order_action_record,
    normalize_order_report_record,
    normalize_order_query_record,
    normalize_position_record,
    normalize_trade_match_record,
    parse_response_records,
    response_cookie,
    split_response,
)


class HuananError(RuntimeError):
    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.status_code = status_code


def _today_trade_date() -> int:
    now = _dt.datetime.now()
    return now.year * 10000 + now.month * 100 + now.day


def _as_int(value: Any, field_name: str) -> int:
    if value is None or value == "":
        raise HuananError(f"{field_name} is required", 400)
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise HuananError(f"{field_name} must be an integer", 400) from exc


def _as_str(value: Any, default: str = "") -> str:
    if value is None:
        return default
    return str(value)


def _first_present(data: dict[str, Any], names: tuple[str, ...], default: Any = None) -> Any:
    for name in names:
        if name in data and data[name] is not None:
            return data[name]
    return default


@dataclass
class HuananRouter:
    person_id: str
    password: str
    account_id: str = ""
    port: int = 6666
    trade_das: str = "smarttradeAPI.entrust.com.tw/tradedas"
    password_type: str = "0"
    auto_connect: bool = True
    log_callbacks: bool = True
    trade_date: int = field(default_factory=_today_trade_date)

    trade_app: Any = field(default=None, init=False)
    com_initialized: bool = field(default=False, init=False)
    initialized: bool = field(default=False, init=False)
    logged_in: bool = field(default=False, init=False)
    connected: bool = field(default=False, init=False)
    stock_connected: bool = field(default=False, init=False)
    futures_connected: bool = field(default=False, init=False)
    overseas_connected: bool = field(default=False, init=False)
    accounts: list[dict[str, Any]] = field(default_factory=list, init=False)
    selected_stock_account: str = field(default="", init=False)
    selected_account: str = field(default="", init=False)
    orders: dict[str, dict[str, Any]] = field(default_factory=dict, init=False)
    last_events: list[dict[str, Any]] = field(default_factory=list, init=False)
    responses_by_cookie: dict[str, dict[str, Any]] = field(default_factory=dict, init=False)
    _pending_requests: dict[str, dict[str, str]] = field(default_factory=dict, init=False)
    _pending_order_actions: list[dict[str, str]] = field(default_factory=list, init=False)
    _order_seq: int = field(default=0, init=False)
    _lock: threading.RLock = field(default_factory=threading.RLock, init=False)
    prog_id: str = field(default="", init=False)

    @classmethod
    def from_env(cls) -> "HuananRouter":
        missing = [name for name in ("HUANAN_PERSON_ID", "HUANAN_PASSWORD") if not os.getenv(name)]
        if missing:
            raise HuananError(f"missing required environment variables: {', '.join(missing)}", 500)

        return cls(
            person_id=os.environ["HUANAN_PERSON_ID"],
            password=os.environ["HUANAN_PASSWORD"],
            account_id=os.getenv("HUANAN_ACCOUNT", ""),
            port=int(os.getenv("HUANAN_PORT", "6666")),
            trade_das=os.getenv("HUANAN_TRADE_DAS", "smarttradeAPI.entrust.com.tw/tradedas"),
            password_type=os.getenv("HUANAN_PASSWORD_TYPE", "0"),
            auto_connect=os.getenv("HUANAN_AUTO_CONNECT", "1").strip().lower() not in {"0", "false", "no"},
            log_callbacks=os.getenv("HUANAN_LOG_CALLBACKS", "1").strip().lower() not in {"0", "false", "no"},
        )

    def startup(self) -> None:
        self._ensure_windows_com()
        self._create_trade_app()
        self._init_trade_app()
        self.login()
        if self.auto_connect:
            self.connect()

    def _ensure_windows_com(self) -> None:
        import sys

        if sys.maxsize > 2**32:
            raise HuananError("Huanan's COM API requires the 32-bit Python environment created by setup.ps1")
        self.com_initialized = True

    def _create_trade_app(self) -> None:
        runtime_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".runtime")
        bridge_host = os.path.join(runtime_dir, "HuananPowerShellHost.exe")
        bridge_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bridge", "HuananBridgeHost.ps1")
        interop_path = os.path.join(runtime_dir, "Interop.DJTRADEOBJLibHNS.dll")
        try:
            from dotnet_bridge import PowerShellTradeApp
        except ImportError as exc:
            raise HuananError("could not import the Hua Nan bridge client") from exc
        try:
            self.trade_app = PowerShellTradeApp(
                bridge_host,
                bridge_script,
                interop_path,
                self.trade_das,
                self.person_id,
                self.password,
                self.password_type,
            )
            self.prog_id = "DJTRADEOBJLibHNS.TradeApp.1 (32-bit PowerShell bridge)"
        except Exception as exc:
            raise HuananError(f"could not create the Huanan .NET COM bridge: {exc}") from exc

    def _call_with_optional_outs(self, method_name: str, *args: Any, out_defaults: tuple[Any, ...] = ()) -> Any:
        method = getattr(self.trade_app, method_name)
        try:
            return method(*args)
        except TypeError:
            if not out_defaults:
                raise
            return method(*args, *out_defaults)

    def _init_trade_app(self) -> None:
        result = self._call_with_optional_outs("Init", self.trade_das, out_defaults=(0, ""))
        ret, err_code, err_msg = self._split_result(result)
        self.initialized = True
        if ret == 0 and (err_code or err_msg):
            raise HuananError(f"Huanan Init failed: {err_code} {err_msg}".strip())

    @staticmethod
    def _split_result(result: Any) -> tuple[int, Any, str]:
        if isinstance(result, tuple):
            ret = int(result[0]) if result else 0
            err_code = result[1] if len(result) > 1 else 0
            err_msg = str(result[2]) if len(result) > 2 else ""
            return ret, err_code, err_msg
        return int(result or 0), 0, ""

    def login(self) -> None:
        result = self._call_with_optional_outs(
            "Login",
            self.person_id,
            self.password,
            self.password_type,
            out_defaults=(0, ""),
        )
        ret, err_code, err_msg = self._split_result(result)
        if ret == 0:
            raise HuananError(f"Huanan Login failed: {err_code} {err_msg}".strip())

        self.logged_in = True
        self._load_accounts()
        self._select_accounts()

    def connect(self) -> None:
        ret = int(self.trade_app.Connect() or 0)
        if ret == 0:
            raise HuananError("Huanan Connect failed")
        self.connected = True
        deadline = _time.monotonic() + 60.0
        while not self.stock_connected and _time.monotonic() < deadline:
            self.pump_messages()
            _time.sleep(0.05)
        if not self.stock_connected:
            raise HuananError(
                "Huanan stock connection timed out; close another TradeObjTest/eZhifa API session and try again"
            )

    def shutdown(self) -> None:
        if self.trade_app is not None:
            try:
                if self.connected:
                    self.trade_app.Disconnect()
            except Exception:
                pass
            try:
                if self.logged_in:
                    self.trade_app.Logout(self.person_id)
            except Exception:
                pass
            try:
                self.trade_app.Fini()
            except Exception:
                pass
            try:
                self.trade_app.Dispose()
            except Exception:
                pass
        if self.com_initialized:
            self.com_initialized = False

    def force_terminate(self) -> None:
        if self.trade_app is not None:
            try:
                force_terminate = getattr(self.trade_app, "ForceTerminate", None)
                if callable(force_terminate):
                    force_terminate()
                else:
                    self.trade_app.Dispose()
            except Exception:
                pass
        self.connected = False
        self.logged_in = False
        self.stock_connected = False
        self.futures_connected = False
        self.overseas_connected = False
        self.com_initialized = False

    def pump_messages(self) -> None:
        if not self.com_initialized or self.trade_app is None:
            return
        for event in self.trade_app.DrainEvents():
            self.handle_data_response(int(event.EventID), str(event.ResponseData))

    def _load_accounts(self) -> None:
        self.accounts.clear()
        count = int(self.trade_app.GetAccountCount() or 0)
        for idx in range(count):
            raw = str(self.trade_app.GetAccount(idx) or "")
            clean = raw.strip().strip("<>")
            fields: dict[str, str] = {}
            field_parts = [part for part in clean.split("|") if part]
            for part in clean.split("|"):
                if "=" in part:
                    key, value = part.split("=", 1)
                    fields[key] = value

            positional_values = []
            for part in field_parts:
                if "=" in part:
                    positional_values.append(part.split("=", 1)[1])
                else:
                    positional_values.append(part)

            account_id = fields.get("AccountID") or fields.get("AccID") or fields.get("ID")
            account_name = fields.get("AccountName") or fields.get("Name")
            person_id = fields.get("UID")
            account_type = fields.get("Type")
            if not account_id and len(positional_values) >= 1:
                account_id = positional_values[0]
            if not account_name and len(positional_values) >= 2:
                account_name = positional_values[1]
            if not person_id and len(positional_values) >= 3:
                person_id = positional_values[2]
            if not account_type and len(positional_values) >= 4:
                account_type = positional_values[3]

            account = {
                "raw": raw,
                "account_id": account_id or "",
                "account_name": account_name or "",
                "person_id": person_id or "",
                "type": int(account_type or 0),
                "fields": fields,
            }
            if account["account_id"]:
                self.accounts.append(account)

    def _select_accounts(self) -> None:
        if not self.accounts:
            raise HuananError("login succeeded but no Huanan accounts were returned")

        if self.account_id:
            matches = [account for account in self.accounts if account["account_id"] == self.account_id]
            if not matches:
                configured_digits = re.sub(r"\D", "", self.account_id)
                if configured_digits:
                    matches = [
                        account
                        for account in self.accounts
                        if re.sub(r"\D", "", account["account_id"]).endswith(configured_digits)
                    ]
            if len(matches) == 1:
                account = matches[0]
                self.selected_account = account["account_id"]
                if account["type"] == 1:
                    self.selected_stock_account = account["account_id"]
            elif not matches:
                raise HuananError(f"HUANAN_ACCOUNT was not found in login account list: {self.account_id}")
            else:
                raise HuananError("HUANAN_ACCOUNT matched more than one login account; use the full broker account ID")

        stock_accounts = [account for account in self.accounts if account["type"] == 1]
        if not self.selected_stock_account and stock_accounts:
            self.selected_stock_account = stock_accounts[0]["account_id"]

        if not self.selected_account:
            self.selected_account = self.selected_stock_account or self.accounts[0]["account_id"]

        if not self.selected_stock_account:
            raise HuananError("no stock account was returned by Huanan login")

    def health(self) -> dict[str, Any]:
        return {
            "server": "ok",
            "com_initialized": self.com_initialized,
            "initialized": self.initialized,
            "logged_in": self.logged_in,
            "connected": self.connected,
            "connections": {
                "stock": self.stock_connected,
                "futures": self.futures_connected,
                "overseas": self.overseas_connected,
            },
            "selected_stock_account": self.selected_stock_account,
            "selected_account": self.selected_account,
            "trade_date": self.trade_date,
            "prog_id": self.prog_id,
            "accounts": [
                {"account_id": account["account_id"], "type": account["type"]}
                for account in self.accounts
            ],
            "orders_count": len(self.orders),
            "last_events": self.last_events[-10:],
        }

    def handle_data_response(self, event_id: int, response_data: str) -> None:
        metadata, records = split_response(response_data)
        event = {
            "event_id": event_id,
            "event": EVENT_NAMES.get(event_id, "unknown"),
            "response": response_data,
            "metadata": metadata,
            "records": records,
            "time": _dt.datetime.now().isoformat(timespec="milliseconds"),
        }

        with self._lock:
            self.last_events.append(event)
            if len(self.last_events) > 200:
                self.last_events = self.last_events[-200:]
            if event_id == 1:
                self._update_connection_state(response_data)
            else:
                cookie = metadata.get("cookie", "")
                pending = self._pending_requests.pop(cookie, {}) if cookie else {}
                if not pending and event_id in {100, 101}:
                    pending = self._pop_pending_order_action()
                if cookie:
                    self.responses_by_cookie[cookie] = event
                    if len(self.responses_by_cookie) > 500:
                        oldest = next(iter(self.responses_by_cookie))
                        self.responses_by_cookie.pop(oldest, None)
                self._apply_response(event_id, records, pending)

        if self.log_callbacks:
            print(f"[Huanan OnDataResponse] {event['event_id']} {event['event']}: {response_data}")

    def _update_connection_state(self, response_data: str) -> None:
        parts = [part.strip() for part in response_data.split(",")]
        if len(parts) < 2:
            return
        try:
            conn_type = int(parts[0])
            connected = int(parts[1]) != 0
        except ValueError:
            return

        if conn_type == 1:
            self.stock_connected = connected
        elif conn_type == 2:
            self.futures_connected = connected
        elif conn_type == 3:
            self.overseas_connected = connected

    def _apply_response(
        self,
        event_id: int,
        records: list[dict[str, str]],
        pending: dict[str, str],
    ) -> None:
        operation = pending.get("operation", "")
        order_id = pending.get("order_id", "")
        if event_id == 100 and order_id and order_id in self.orders and records:
            self._apply_order_report(records[0], operation, order_id)
            return
        if event_id == 101 and order_id and order_id in self.orders and records:
            normalized = normalize_order_action_record(records[0])
            order = self.orders[order_id]
            order.update(normalized)
            success_status = {
                "create_order": "accepted",
                "modify_order": "modified",
                "cancel_order": "cancelled",
            }.get(operation, "accepted")
            order["status"] = success_status if normalized["Valid"] else "rejected"
            return
        if event_id == 102 and operation == "query_orders":
            self._merge_order_query_records(records)

    def _apply_order_report(self, record: dict[str, str], operation: str, order_id: str) -> None:
        normalized = normalize_order_report_record(record)
        order = self.orders[order_id]
        order.update(normalized)
        op = _as_str(normalized.get("OP"))
        order["status"] = {
            "11": "accepted",
            "12": "rejected",
            "21": "modified",
            "22": "modify_rejected",
            "31": "cancelled",
            "32": "cancel_rejected",
            "40": "filled",
        }.get(op, order.get("status", "submitted"))

    def _merge_order_query_records(self, records: list[dict[str, str]]) -> None:
        for record in records:
            normalized = normalize_order_query_record(record)
            oid = _as_str(normalized.get("OID"))
            order_no = _as_str(normalized.get("OrderNo"))
            if not oid and not order_no:
                continue

            target_id = ""
            for order_id, order in self.orders.items():
                if oid and _as_str(order.get("OID")) == oid:
                    target_id = order_id
                    break
                if order_no and _as_str(order.get("OrderNo")) == order_no:
                    target_id = order_id
                    break

            if target_id:
                self.orders[target_id].update(normalized)
                self.orders[target_id]["status"] = normalized.get("Status") or normalized.get("OrderStatus") or "updated"

    def _register_request(self, result: Any, operation: str, order_id: str = "") -> str:
        result_text = _as_str(result)
        cookie = response_cookie(result_text)
        if cookie:
            with self._lock:
                self._pending_requests[cookie] = {"operation": operation, "order_id": order_id}
        return cookie

    def _enqueue_pending_order_action(self, operation: str, order_id: str) -> None:
        with self._lock:
            self._pending_order_actions.append({"operation": operation, "order_id": order_id})

    def _pop_pending_order_action(self) -> dict[str, str]:
        with self._lock:
            if not self._pending_order_actions:
                return {}
            return self._pending_order_actions.pop(0)

    def _discard_pending_order_action(self, order_id: str) -> None:
        with self._lock:
            self._pending_order_actions = [item for item in self._pending_order_actions if item.get("order_id") != order_id]

    def wait_for_response(self, cookie: str, timeout: float = 30.0) -> dict[str, Any] | None:
        if not cookie:
            return None
        with self._lock:
            existing = self.responses_by_cookie.get(cookie)
        if existing is not None:
            return existing
        deadline = _time.monotonic() + timeout
        while _time.monotonic() < deadline:
            self.pump_messages()
            with self._lock:
                event = self.responses_by_cookie.get(cookie)
            if event is not None:
                return event
            _time.sleep(0.01)
        return None

    @staticmethod
    def _validate_wait_ms(wait_ms: int) -> None:
        if wait_ms < 0 or wait_ms > 60000:
            raise HuananError("wait_ms must be between 0 and 60000", 400)

    def _await_query_response(
        self,
        result: Any,
        operation: str,
        wait_ms: int,
    ) -> list[dict[str, Any]]:
        self._validate_wait_ms(wait_ms)

        result_text = _as_str(result)
        cookie = self._register_request(result_text, operation)
        if not cookie:
            raise HuananError(f"{operation} did not return a broker cookie")

        event = self.wait_for_response(cookie, wait_ms / 1000)
        if event is None:
            raise HuananError(f"{operation} timed out waiting for broker callback", 504)

        return self._format_query_records(operation, event.get("records", []))

    def _await_order_response(
        self,
        result: Any,
        operation: str,
        order_id: str,
        wait_ms: int,
    ) -> dict[str, Any]:
        self._validate_wait_ms(wait_ms)

        result_text = _as_str(result)
        cookie = self._register_request(result_text, operation, order_id)
        if cookie:
            event = self.wait_for_response(cookie, wait_ms / 1000)
            if event is None:
                raise HuananError(f"{operation} timed out waiting for broker callback", 504)
            self._apply_response(
                int(event.get("event_id", 0)),
                event.get("records", []),
                {"operation": operation, "order_id": order_id},
            )
        else:
            with self._lock:
                current_order = dict(self.orders.get(order_id, {}))
            if not current_order:
                raise HuananError(f"{operation} local order state was not found")
            previous_status = _as_str(current_order.get("status"))
            self._enqueue_pending_order_action(operation, order_id)
            if not self._wait_for_order_status_change(order_id, previous_status, wait_ms / 1000):
                self._discard_pending_order_action(order_id)
                raise HuananError(f"{operation} timed out waiting for broker callback", 504)

        with self._lock:
            order = dict(self.orders.get(order_id, {}))
        if not order:
            raise HuananError(f"{operation} completed but local order state was not found")
        return self._format_local_order_response(order, cookie)

    def _wait_for_order_status_change(self, order_id: str, previous_status: str, timeout: float) -> bool:
        deadline = _time.monotonic() + timeout
        while _time.monotonic() < deadline:
            self.pump_messages()
            with self._lock:
                order = dict(self.orders.get(order_id, {}))
            if order and _as_str(order.get("status")) != previous_status:
                return True
            _time.sleep(0.01)
        return False

    def _wait_for_order_identifiers(self, order_id: str, timeout: float) -> dict[str, Any]:
        deadline = _time.monotonic() + timeout
        while _time.monotonic() < deadline:
            self.pump_messages()
            with self._lock:
                order = dict(self.orders.get(order_id, {}))
            if order:
                oid = _as_str(order.get("OID") or order.get("oid"))
                order_no = _as_str(order.get("OrderNo") or order.get("order_no"))
                if oid or order_no:
                    return order
            _time.sleep(0.01)
        with self._lock:
            return dict(self.orders.get(order_id, {}))

    def _refresh_orders_from_broker(self, account_id: str, wait_ms: int) -> list[dict[str, Any]]:
        return self.query_orders(force_query=1, account_id=account_id, wait_ms=wait_ms)

    @staticmethod
    def _orders_match_candidate(order: dict[str, Any], candidate: dict[str, Any]) -> bool:
        if candidate.get("oid") and candidate.get("oid") == order.get("OID"):
            return True
        if candidate.get("order_no") and candidate.get("order_no") == order.get("OrderNo"):
            return True
        if (
            candidate.get("account_id") == order.get("account_id")
            and candidate.get("symbol") == order.get("symbol")
            and _as_str(candidate.get("price")) == _as_str(order.get("price"))
            and candidate.get("side") == HuananRouter._format_side(order.get("BS"))
        ):
            return True
        return False

    def _merge_broker_order_into_local(self, order_id: str, broker_order: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            local = self.orders.get(order_id, {})
            local.update(
                {
                    "account_id": broker_order.get("account_id"),
                    "TradeDate": broker_order.get("trade_date"),
                    "TT": broker_order.get("trade_type"),
                    "OT": broker_order.get("order_type"),
                    "BS": {"B": 1, "S": 2}.get(_as_str(broker_order.get("side")), local.get("BS")),
                    "symbol": broker_order.get("symbol"),
                    "PT": broker_order.get("price_type"),
                    "price": broker_order.get("price"),
                    "qty": broker_order.get("qty"),
                    "OrderNo": broker_order.get("order_no"),
                    "QMatch": broker_order.get("matched_qty"),
                    "QCancel": broker_order.get("cancelled_qty"),
                    "status": broker_order.get("status"),
                    "OID": broker_order.get("oid"),
                    "PreOrder": broker_order.get("pre_order"),
                    "QCurrent": broker_order.get("current_qty"),
                    "OrderStatus": broker_order.get("order_status"),
                    "Code": broker_order.get("code"),
                    "CodeMsg": broker_order.get("message"),
                    "Cond": broker_order.get("time_in_force"),
                }
            )
            return dict(local)

    def _resolve_order_from_broker(
        self,
        account_id: str,
        wait_ms: int,
        order_no: str = "",
        oid: str = "",
        candidate: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        broker_orders = self._refresh_orders_from_broker(account_id, wait_ms)
        if order_no or oid:
            for broker_order in broker_orders:
                if order_no and broker_order.get("order_no") == order_no:
                    return broker_order
                if oid and broker_order.get("oid") == oid:
                    return broker_order
        if candidate:
            for broker_order in broker_orders:
                if self._orders_match_candidate(candidate, broker_order):
                    return broker_order
        raise HuananError("could not resolve broker order from query results", 504)

    @staticmethod
    def _format_query_records(operation: str, records: list[dict[str, str]]) -> list[dict[str, Any]]:
        if operation == "query_positions":
            return [HuananRouter._clean_record(normalize_position_record(record)) for record in records]
        if operation == "query_orders":
            return [HuananRouter._format_order_query_record(record) for record in records]
        if operation == "query_trades":
            return [HuananRouter._clean_record(normalize_trade_match_record(record)) for record in records]
        return [dict(record) for record in records]

    @staticmethod
    def _clean_record(record: dict[str, Any]) -> dict[str, Any]:
        cleaned = dict(record)
        cleaned.pop("raw_fields", None)
        return cleaned

    @staticmethod
    def _format_order_query_record(record: dict[str, str]) -> dict[str, Any]:
        normalized = HuananRouter._clean_record(normalize_order_query_record(record))
        return {
            "account_id": normalized.get("account_id"),
            "trade_date": normalized.get("TradeDate"),
            "trade_type": normalized.get("TT"),
            "order_type": normalized.get("OT"),
            "side": HuananRouter._format_side(normalized.get("BS")),
            "symbol": normalized.get("StockID"),
            "price_type": normalized.get("PT"),
            "price": normalized.get("Price"),
            "qty": normalized.get("Qty"),
            "order_no": normalized.get("OrderNo"),
            "matched_qty": normalized.get("QMatch"),
            "cancelled_qty": normalized.get("QCancel"),
            "status": HuananRouter._derive_order_status(normalized),
            "oid": normalized.get("OID"),
            "pre_order": normalized.get("PreOrder"),
            "current_qty": normalized.get("QCurrent"),
            "order_status": normalized.get("OrderStatus"),
            "code": normalized.get("Code"),
            "message": normalized.get("CodeMsg"),
            "time_in_force": normalized.get("Cond"),
        }

    @staticmethod
    def _format_local_order_response(order: dict[str, Any], cookie: str) -> dict[str, Any]:
        qty = order.get("qty") or 0
        matched_qty = order.get("matched_qty") or 0
        current_qty = order.get("current_qty")
        if current_qty is None:
            current_qty = qty
        cancelled_qty = max(qty - matched_qty - current_qty, 0)
        return {
            "account_id": order.get("account_id"),
            "trade_date": order.get("TradeDate"),
            "trade_type": order.get("TT"),
            "order_type": order.get("OT"),
            "side": HuananRouter._format_side(order.get("BS")),
            "symbol": order.get("symbol"),
            "price_type": order.get("PT"),
            "price": order.get("price"),
            "qty": qty,
            "order_no": order.get("OrderNo"),
            "matched_qty": matched_qty,
            "cancelled_qty": cancelled_qty,
            "status": order.get("status"),
            "oid": order.get("OID"),
            "pre_order": order.get("PreOrder", 0),
            "current_qty": current_qty,
            "order_status": order.get("OrderStatus"),
            "code": order.get("Code"),
            "message": order.get("CodeMsg"),
            "time_in_force": order.get("Cond"),
            "quantity_unit": order.get("quantity_unit"),
            "cookie": cookie,
            "com_result": order.get("com_result"),
        }

    @staticmethod
    def _format_side(value: Any) -> str | None:
        if value == 1:
            return "B"
        if value == 2:
            return "S"
        return None

    @staticmethod
    def _derive_order_status(normalized: dict[str, Any]) -> str:
        qty = normalized.get("Qty") or 0
        matched_qty = normalized.get("QMatch") or 0
        cancelled_qty = normalized.get("QCancel") or 0

        if matched_qty > 0 and cancelled_qty > 0:
            return "partially_cancelled"
        if matched_qty >= qty and qty > 0:
            return "filled"
        if matched_qty > 0:
            return "partially_filled"
        if cancelled_qty >= qty and qty > 0:
            return "cancelled"
        if cancelled_qty > 0:
            return "partially_cancelled"
        if normalized.get("OrderNo") or normalized.get("OID"):
            return "working"
        if normalized.get("PreOrder"):
            return "pending"
        return "unknown"

    def _new_order_id(self) -> str:
        self._order_seq += 1
        return f"hn_{self.trade_date}_{self._order_seq:04d}"

    def _account(self, payload: dict[str, Any] | None = None, stock: bool = True) -> str:
        payload = payload or {}
        account_id = _as_str(payload.get("account_id") or payload.get("account") or "")
        if account_id:
            return account_id
        return self.selected_stock_account if stock else self.selected_account

    def create_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        wait_ms = _as_int(payload.get("wait_ms", 30000), "wait_ms")
        account_id = self._account(payload, stock=True)
        symbol = _as_str(payload.get("symbol") or payload.get("stock_id"))
        if not symbol:
            raise HuananError("symbol is required", 400)

        qty = _as_int(payload.get("qty"), "qty")
        if qty <= 0:
            raise HuananError("qty must be greater than zero", 400)
        action = payload.get("BS", payload.get("action", payload.get("side")))
        if action in (None, ""):
            raise HuananError("action is required", 400)
        try:
            bs = _as_int(enum_value(action, ACTION_TO_BS, None, "action"), "BS")
            tt = _as_int(enum_value(payload.get("TT", payload.get("trade_type")), TRADE_TYPE_TO_TT, 0, "trade_type"), "TT")
            ot = _as_int(enum_value(payload.get("OT", payload.get("order_type", payload.get("order_kind"))), ORDER_TYPE_TO_OT, 0, "order_type"), "OT")
            pt = _as_int(enum_value(payload.get("PT", payload.get("price_type")), PRICE_TYPE_TO_PT, 0, "price_type"), "PT")
            pay_type = _as_int(enum_value(payload.get("PayType", payload.get("pay_type")), PAY_TYPE_TO_VALUE, 0, "pay_type"), "PayType")
            cond = _as_str(enum_value(payload.get("Cond", payload.get("time_in_force")), TIME_IN_FORCE_TO_COND, "0", "time_in_force"))
        except ValueError as exc:
            raise HuananError(str(exc), 400) from exc
        if bs not in {1, 2}:
            raise HuananError("BS/action must be BUY(1) or SELL(2)", 400)
        if tt not in {0, 1, 2, 5, 7}:
            raise HuananError("unsupported trade_type/TT", 400)
        if ot not in {0, 1, 2, 9, 16, 17, 18}:
            raise HuananError("unsupported order_type/OT", 400)
        if pt not in {0, 1, 2, 3, 4}:
            raise HuananError("unsupported price_type/PT", 400)
        if cond not in {"0", "1", "2"}:
            raise HuananError("unsupported time_in_force/Cond", 400)
        price = _as_str(payload.get("price"), "0")
        if pt == 0:
            try:
                numeric_price = Decimal(price)
                if not numeric_price.is_finite() or numeric_price <= 0:
                    raise HuananError("a positive price is required for a limit order", 400)
            except InvalidOperation as exc:
                raise HuananError("price must be numeric", 400) from exc
        elif pt == 4:
            price = "0"
        broker = _as_str(payload.get("broker", payload.get("Broker", "")))
        trade_date = _as_int(payload.get("trade_date", self.trade_date), "trade_date")

        result = self.trade_app.Stock_NewOrder(
            account_id,
            trade_date,
            tt,
            ot,
            bs,
            symbol,
            qty,
            pt,
            price,
            broker,
            pay_type,
            cond,
        )

        order_id = self._new_order_id()
        order = {
            "order_id": order_id,
            "account_id": account_id,
            "OID": "",
            "OrderNo": "",
            "TradeDate": trade_date,
            "TT": tt,
            "OT": ot,
            "BS": bs,
            "symbol": symbol,
            "qty": qty,
            "quantity_unit": broker_quantity_unit(tt),
            "price": price,
            "PT": pt,
            "PayType": pay_type,
            "Cond": cond,
            "current_qty": qty,
            "matched_qty": 0,
            "status": "submitted",
            "com_result": _as_str(result),
        }

        with self._lock:
            self.orders[order_id] = order
        response = self._await_order_response(result, "create_order", order_id, wait_ms)
        if not response.get("order_no") and not response.get("oid"):
            broker_order = self._resolve_order_from_broker(account_id, wait_ms, candidate=order)
            response = self._format_local_order_response(self._merge_broker_order_into_local(order_id, broker_order), response.get("cookie", ""))
        return response

    def _order_from_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        order_id = _as_str(payload.get("order_id"))
        if order_id:
            order = self.orders.get(order_id)
            if order is None:
                raise HuananError(f"unknown order_id: {order_id}", 404)
            merged = dict(order)
            merged.update(payload)
            return merged

        order_no = _as_str(payload.get("order_no"))
        oid = _as_str(payload.get("oid"))
        if order_no or oid:
            with self._lock:
                for order in self.orders.values():
                    if order_no and _as_str(order.get("OrderNo")) == order_no:
                        merged = dict(order)
                        merged.update(payload)
                        return merged
                    if oid and _as_str(order.get("OID")) == oid:
                        merged = dict(order)
                        merged.update(payload)
                        return merged

        required = ("OID", "OrderNo", "symbol", "qty")
        missing = [name for name in required if not payload.get(name)]
        if missing:
            raise HuananError(f"order_no/oid is required unless broker fields are supplied: {', '.join(missing)}", 400)
        return dict(payload)

    def cancel_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        wait_ms = _as_int(payload.get("wait_ms", 30000), "wait_ms")
        order = self._order_from_payload(payload)
        account_id = self._account(order, stock=True)
        order_id = _as_str(order.get("order_id"))
        oid = _as_str(order.get("OID") or order.get("oid"))
        order_no = _as_str(order.get("OrderNo") or order.get("order_no"))
        if (order_no or oid) and not order_id:
            broker_order = self._resolve_order_from_broker(account_id, wait_ms, order_no=order_no, oid=oid)
            order = dict(broker_order)
            order.update(payload)
            oid = _as_str(order.get("oid") or order.get("OID"))
            order_no = _as_str(order.get("order_no") or order.get("OrderNo"))
        if order_id and not oid and not order_no:
            refreshed_order = self._wait_for_order_identifiers(order_id, wait_ms / 1000)
            if refreshed_order:
                order = dict(refreshed_order)
                order.update(payload)
                oid = _as_str(order.get("OID") or order.get("oid"))
                order_no = _as_str(order.get("OrderNo") or order.get("order_no"))
        symbol = _as_str(order.get("symbol") or order.get("StockID") or order.get("stock_id"))
        if not oid and not order_no:
            raise HuananError("order has no OID/OrderNo yet; wait for order callback or query orders first", 409)

        tt = _as_int(order.get("TT", 0), "TT")
        ot = _as_int(order.get("OT", 0), "OT")
        bs = _as_int(order.get("BS", 1), "BS")
        qty = _as_int(payload.get("cancel_qty", 0), "cancel_qty")
        if qty < 0:
            raise HuananError("cancel_qty must be zero or greater", 400)
        qcurrent = _as_int(_first_present(order, ("QCurrent", "current_qty", "qcurrent"), order.get("qty", 0)), "current_qty")
        qmatch = _as_int(_first_present(order, ("QMatch", "matched_qty", "qmatch"), 0), "matched_qty")
        pre_order = _as_int(_first_present(order, ("PreOrder", "pre_order", "nPreOrder"), 0), "pre_order")
        price = _as_str(_first_present(order, ("Price", "price", "szPrice"), "0"))
        cond = self._input_cond(_as_str(_first_present(order, ("Cond", "time_in_force"), "0")))
        trade_date = _as_int(_first_present(order, ("TradeDate", "trade_date"), self.trade_date), "trade_date")

        result = self.trade_app.Stock_CancelOrder(
            account_id,
            trade_date,
            tt,
            ot,
            oid,
            order_no,
            symbol,
            bs,
            qty,
            qcurrent,
            qmatch,
            pre_order,
            price,
            cond,
        )

        if order_id in self.orders:
            self.orders[order_id]["status"] = "cancel_requested"
            self.orders[order_id]["com_result"] = _as_str(result)
            return self._await_order_response(result, "cancel_order", order_id, wait_ms)
        if not order_id:
            temp_order_id = self._new_order_id()
            temp_order = {
                "order_id": temp_order_id,
                "account_id": account_id,
                "OID": oid,
                "OrderNo": order_no,
                "TradeDate": trade_date,
                "TT": tt,
                "OT": ot,
                "BS": bs,
                "symbol": symbol,
                "qty": _first_present(order, ("qty", "Qty"), 0),
                "price": price,
                "PT": _first_present(order, ("price_type", "PT"), 0),
                "Cond": _first_present(order, ("time_in_force", "Cond"), "0"),
                "current_qty": qcurrent,
                "matched_qty": qmatch,
                "status": "cancel_requested",
                "com_result": _as_str(result),
            }
            with self._lock:
                self.orders[temp_order_id] = temp_order
            return self._await_order_response(result, "cancel_order", temp_order_id, wait_ms)
        raise HuananError("cancel_order could not prepare local order state")

    def modify_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        wait_ms = _as_int(payload.get("wait_ms", 30000), "wait_ms")
        if not any(name in payload for name in ("new_qty", "price", "price_type", "PT", "time_in_force", "Cond")):
            raise HuananError("modify requires new_qty, price, price_type, or time_in_force", 400)
        order = self._order_from_payload(payload)
        account_id = self._account(order, stock=True)
        order_id = _as_str(order.get("order_id"))
        oid = _as_str(order.get("OID") or order.get("oid"))
        order_no = _as_str(order.get("OrderNo") or order.get("order_no"))
        if order_id and not oid and not order_no:
            refreshed_order = self._wait_for_order_identifiers(order_id, wait_ms / 1000)
            if refreshed_order:
                order = dict(refreshed_order)
                order.update(payload)
                oid = _as_str(order.get("OID") or order.get("oid"))
                order_no = _as_str(order.get("OrderNo") or order.get("order_no"))
        symbol = _as_str(order.get("symbol") or order.get("StockID") or order.get("stock_id"))
        if not oid and not order_no:
            raise HuananError("order has no OID/OrderNo yet; wait for order callback or query orders first", 409)

        tt = _as_int(order.get("TT", 0), "TT")
        ot = _as_int(order.get("OT", 0), "OT")
        bs = _as_int(order.get("BS", 1), "BS")
        qty = _as_int(payload.get("new_qty", order.get("qty")), "new_qty")
        if qty <= 0:
            raise HuananError("new_qty must be greater than zero", 400)
        qcurrent = _as_int(_first_present(order, ("QCurrent", "current_qty", "qcurrent"), qty), "current_qty")
        qmatch = _as_int(_first_present(order, ("QMatch", "matched_qty", "qmatch"), 0), "matched_qty")
        pre_order = _as_int(_first_present(order, ("PreOrder", "pre_order", "nPreOrder"), 0), "pre_order")

        new_price = _as_str(payload.get("price", ""))
        change_price = 1 if new_price != "" else 0
        try:
            new_pt = _as_str(enum_value(payload.get("PT", payload.get("price_type")), PRICE_TYPE_TO_PT, order.get("PT", 0), "price_type"))
            new_cond = _as_str(enum_value(payload.get("Cond", payload.get("time_in_force")), TIME_IN_FORCE_TO_COND, self._input_cond(_as_str(order.get("Cond", "0"))), "time_in_force"))
        except ValueError as exc:
            raise HuananError(str(exc), 400) from exc
        cond = self._input_cond(_as_str(order.get("Cond", "0")))
        trade_date = _as_int(_first_present(order, ("TradeDate", "trade_date"), self.trade_date), "trade_date")

        result = self.trade_app.Stock_ModifyOrder(
            account_id,
            trade_date,
            tt,
            ot,
            oid,
            order_no,
            symbol,
            bs,
            qty,
            qcurrent,
            qmatch,
            pre_order,
            new_price,
            new_pt,
            change_price,
            new_cond,
            cond,
        )

        if order_id in self.orders:
            self.orders[order_id]["status"] = "modify_requested"
            self.orders[order_id]["com_result"] = _as_str(result)
            if new_price != "":
                self.orders[order_id]["price"] = new_price
            if "new_qty" in payload:
                self.orders[order_id]["qty"] = qty
                self.orders[order_id]["current_qty"] = qty
        return self._await_order_response(result, "modify_order", order_id, wait_ms)

    @staticmethod
    def _input_cond(value: str) -> str:
        return {"R": "0", "F": "1", "I": "2"}.get(value.upper(), value)

    def query_orders(self, force_query: int = 0, account_id: str = "", wait_ms: int = 30000) -> list[dict[str, Any]]:
        account = account_id or self.selected_stock_account
        result = self.trade_app.Stock_QueryOrder(account, int(force_query))
        return self._await_query_response(result, "query_orders", wait_ms)

    def query_trades(self, force_query: int = 0, account_id: str = "", wait_ms: int = 30000) -> list[dict[str, Any]]:
        account = account_id or self.selected_stock_account
        result = self.trade_app.Stock_QueryMatch(account, int(force_query))
        return self._await_query_response(result, "query_trades", wait_ms)

    def query_positions(self, force_query: int = 0, account_id: str = "", wait_ms: int = 30000) -> list[dict[str, Any]]:
        account = account_id or self.selected_stock_account
        result = self.trade_app.Stock_QueryPosition(account, self.trade_date, int(force_query))
        return self._await_query_response(result, "query_positions", wait_ms)

    def query_data(self, payload: dict[str, Any]) -> dict[str, Any]:
        api = _as_str(payload.get("api"))
        if not api:
            raise HuananError("api is required", 400)
        params = _as_str(payload.get("params", payload.get("param", "")))
        account = self._account(payload, stock=False)
        wait_ms = _as_int(payload.get("wait_ms", 30000), "wait_ms")
        result = self.trade_app.MIX_QueryData(account, api, params)
        if wait_ms < 0 or wait_ms > 60000:
            raise HuananError("wait_ms must be between 0 and 60000", 400)

        result_text = _as_str(result)
        cookie = self._register_request(result_text, "query_data")
        if not cookie:
            raise HuananError("query_data did not return a broker cookie")

        event = self.wait_for_response(cookie, wait_ms / 1000)
        if event is None:
            raise HuananError("query_data timed out waiting for broker callback", 504)

        response = dict(event)
        response["cookie"] = cookie
        response["com_result"] = result_text
        response["account_id"] = account
        response["api"] = api
        response["params"] = params
        return response

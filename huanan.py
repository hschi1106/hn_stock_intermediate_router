from __future__ import annotations

import datetime as _dt
import os
import re
import threading
from dataclasses import dataclass, field
from typing import Any


class HuananError(RuntimeError):
    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.status_code = status_code


EVENT_NAMES = {
    1: "connection",
    100: "report",
    101: "order_response",
    102: "trade_query",
    103: "account_query",
}

CONNECTION_TYPES = {
    1: "stock",
    2: "futures",
    3: "overseas",
}

ACTION_TO_BS = {
    "BUY": 1,
    "B": 1,
    "買": 1,
    "買進": 1,
    "SELL": 2,
    "S": 2,
    "賣": 2,
    "賣出": 2,
}

PRICE_TYPE_TO_PT = {
    "LMT": 0,
    "LIMIT": 0,
    "限價": 0,
    "MKT": 1,
    "MARKET": 1,
    "市價": 1,
}

TIME_IN_FORCE_TO_COND = {
    "ROD": "0",
    "FOK": "1",
    "IOC": "2",
    0: "0",
    1: "1",
    2: "2",
}

ORDER_TYPE_TO_PAY_TYPE = {
    "CASH": 0,
    "現股": 0,
}

TRADE_TYPE_TO_TT = {
    "REGULAR": 0,
    "NORMAL": 0,
    "一般": 0,
}

ORDER_KIND_TO_OT = {
    "REGULAR": 0,
    "NORMAL": 0,
    "一般": 0,
}

DEFAULT_PROG_IDS = (
    "{CA21A016-FA04-41C5-AD06-536BF37D85AE}",
    "apiHNS.TradeApp",
    "DJTRADEOBJLibHNS.TradeApp",
    "DJTRADEOBJHNS.TradeApp",
    "DJTRADEOBJ.TradeApp",
)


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


def _enum(value: Any, mapping: dict[Any, Any], default: Any, field_name: str) -> Any:
    if value is None or value == "":
        return default
    if value in mapping:
        return mapping[value]
    if isinstance(value, str):
        key = value.strip().upper()
        if key in mapping:
            return mapping[key]
    return value


def _first_present(data: dict[str, Any], names: tuple[str, ...], default: Any = None) -> Any:
    for name in names:
        if name in data and data[name] is not None:
            return data[name]
    return default


def _normalize_record_keys(record: dict[str, Any]) -> dict[str, Any]:
    out = dict(record)
    lower = {str(k).lower(): v for k, v in record.items()}
    for canonical, aliases in {
        "OID": ("oid",),
        "OrderNo": ("orderno", "order_no"),
        "TradeDate": ("tradedate", "trade_date"),
        "StockID": ("stockid", "symbol"),
        "QCurrent": ("qcurrent", "current_qty"),
        "QMatch": ("qmatch", "matched_qty"),
    }.items():
        for alias in aliases:
            if alias in lower and canonical not in out:
                out[canonical] = lower[alias]
    return out


def parse_response_records(response: str) -> list[dict[str, str]]:
    """Best-effort parser for Huanan's XML-like/piped callback payloads."""
    if not response:
        return []

    records: list[dict[str, str]] = []
    for content in re.findall(r"<([^<>]+)>", response):
        content = content.strip()
        if not content or content.startswith("/"):
            continue

        record: dict[str, str] = {}

        for key, value in re.findall(r"([\w\u4e00-\u9fff]+)\s*=\s*'([^']*)'", content):
            record[key] = value

        for key, value in re.findall(r"([\w\u4e00-\u9fff]+)\s*=\s*\"([^\"]*)\"", content):
            record[key] = value

        for key, value in re.findall(r"([\w\u4e00-\u9fff]+)=([^|,\s>\"']+)", content):
            record[key] = value

        if record:
            records.append(record)

    return records


class TradeAppEvents:
    def OnDataResponse(self, nEventID: int, sResponseData: str) -> None:  # noqa: N802 - COM event name
        router = getattr(self, "_router", None)
        if router is not None:
            router.handle_data_response(nEventID, sResponseData)


@dataclass
class HuananRouter:
    person_id: str
    password: str
    account_id: str = ""
    port: int = 6666
    trade_das: str = "smarttradeAPI.entrust.com.tw/tradedas"
    password_type: str = "0"
    prog_id: str = ""
    auto_connect: bool = True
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
    _order_seq: int = field(default=0, init=False)
    _lock: threading.RLock = field(default_factory=threading.RLock, init=False)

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
            prog_id=os.getenv("HUANAN_PROG_ID", ""),
            auto_connect=os.getenv("HUANAN_AUTO_CONNECT", "1").strip().lower() not in {"0", "false", "no"},
        )

    def startup(self) -> None:
        self._ensure_windows_com()
        self._create_trade_app()
        self._init_trade_app()
        self.login()
        if self.auto_connect:
            self.connect()

    def _ensure_windows_com(self) -> None:
        try:
            import pythoncom  # type: ignore
        except ImportError as exc:
            raise HuananError("pywin32 is required; install it with `pip install pywin32`") from exc

        pythoncom.CoInitialize()
        self.com_initialized = True

    def _create_trade_app(self) -> None:
        try:
            import win32com.client  # type: ignore
        except ImportError as exc:
            raise HuananError("pywin32 is required; install it with `pip install pywin32`") from exc

        candidates = (self.prog_id,) if self.prog_id else DEFAULT_PROG_IDS
        errors: list[str] = []
        for prog_id in candidates:
            if not prog_id:
                continue
            try:
                self.trade_app = win32com.client.DispatchWithEvents(prog_id, TradeAppEvents)
                self.trade_app._router = self
                self.prog_id = prog_id
                return
            except Exception as exc:  # COM registration errors vary by environment.
                errors.append(f"{prog_id}: {exc}")

        raise HuananError(
            "could not create Huanan COM TradeApp. Set HUANAN_PROG_ID if your installation uses a different ProgID. "
            + "Tried: "
            + "; ".join(errors)
        )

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
        if self.com_initialized:
            try:
                import pythoncom  # type: ignore

                pythoncom.CoUninitialize()
            except Exception:
                pass

    def pump_messages(self) -> None:
        if not self.com_initialized:
            return
        import pythoncom  # type: ignore

        pythoncom.PumpWaitingMessages()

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
            for account in self.accounts:
                if account["account_id"] == self.account_id:
                    self.selected_account = account["account_id"]
                    if account["type"] == 1:
                        self.selected_stock_account = account["account_id"]
                    break
            else:
                raise HuananError(f"HUANAN_ACCOUNT was not found in login account list: {self.account_id}")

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
            "accounts": self.accounts,
            "orders_count": len(self.orders),
            "last_events": self.last_events[-10:],
        }

    def handle_data_response(self, event_id: int, response_data: str) -> None:
        event = {
            "event_id": event_id,
            "event": EVENT_NAMES.get(event_id, "unknown"),
            "response": response_data,
            "records": parse_response_records(response_data),
            "time": _dt.datetime.now().isoformat(timespec="seconds"),
        }

        with self._lock:
            self.last_events.append(event)
            if len(self.last_events) > 200:
                self.last_events = self.last_events[-200:]
            if event_id == 1:
                self._update_connection_state(response_data)
            else:
                self._merge_order_records(event["records"])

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

    def _merge_order_records(self, records: list[dict[str, Any]]) -> None:
        for record in records:
            normalized = _normalize_record_keys(record)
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
                self.orders[target_id]["status"] = normalized.get("Status", self.orders[target_id].get("status", "updated"))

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
        account_id = self._account(payload, stock=True)
        symbol = _as_str(payload.get("symbol") or payload.get("stock_id"))
        if not symbol:
            raise HuananError("symbol is required", 400)

        qty = _as_int(payload.get("qty"), "qty")
        price = _as_str(payload.get("price"), "0")
        action = payload.get("action", payload.get("side", "Buy"))
        bs = _as_int(_enum(payload.get("BS", action), ACTION_TO_BS, 1, "BS"), "BS")
        tt = _as_int(_enum(payload.get("TT", payload.get("trade_type")), TRADE_TYPE_TO_TT, 0, "TT"), "TT")
        ot = _as_int(_enum(payload.get("OT", payload.get("order_kind")), ORDER_KIND_TO_OT, 0, "OT"), "OT")
        pt = _as_int(_enum(payload.get("PT", payload.get("price_type")), PRICE_TYPE_TO_PT, 0, "PT"), "PT")
        pay_type = _as_int(_enum(payload.get("PayType", payload.get("order_type")), ORDER_TYPE_TO_PAY_TYPE, 0, "PayType"), "PayType")
        cond = _as_str(_enum(payload.get("Cond", payload.get("time_in_force")), TIME_IN_FORCE_TO_COND, "0", "Cond"))
        broker = _as_str(payload.get("broker", payload.get("Broker", "")))

        if price in {"", "0", "0.0"} and "PT" not in payload and "price_type" not in payload:
            pt = 1
            price = "0"

        result = self.trade_app.Stock_NewOrder(
            account_id,
            self.trade_date,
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
            "TradeDate": self.trade_date,
            "TT": tt,
            "OT": ot,
            "BS": bs,
            "symbol": symbol,
            "qty": qty,
            "price": price,
            "PT": pt,
            "PayType": pay_type,
            "Cond": cond,
            "current_qty": qty,
            "matched_qty": 0,
            "status": "submitted",
            "com_result": _as_str(result),
        }
        records = parse_response_records(order["com_result"])
        if records:
            order.update(_normalize_record_keys(records[0]))

        with self._lock:
            self.orders[order_id] = order

        return {"order_id": order_id, "com_result": _as_str(result), "order": order}

    def _order_from_payload(self, payload: dict[str, Any]) -> dict[str, Any]:
        order_id = _as_str(payload.get("order_id"))
        if order_id:
            order = self.orders.get(order_id)
            if order is None:
                raise HuananError(f"unknown order_id: {order_id}", 404)
            merged = dict(order)
            merged.update(payload)
            return merged

        required = ("OID", "OrderNo", "symbol", "qty")
        missing = [name for name in required if not payload.get(name)]
        if missing:
            raise HuananError(f"order_id is required unless broker fields are supplied: {', '.join(missing)}", 400)
        return dict(payload)

    def cancel_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        order = self._order_from_payload(payload)
        account_id = self._account(order, stock=True)
        order_id = _as_str(order.get("order_id"))
        oid = _as_str(order.get("OID") or order.get("oid"))
        order_no = _as_str(order.get("OrderNo") or order.get("order_no"))
        symbol = _as_str(order.get("symbol") or order.get("StockID") or order.get("stock_id"))
        if not oid and not order_no:
            raise HuananError("order has no OID/OrderNo yet; wait for order callback or query orders first", 409)

        tt = _as_int(order.get("TT", 0), "TT")
        ot = _as_int(order.get("OT", 0), "OT")
        bs = _as_int(order.get("BS", 1), "BS")
        qty = _as_int(order.get("qty"), "qty")
        qcurrent = _as_int(_first_present(order, ("QCurrent", "current_qty", "qcurrent"), qty), "current_qty")
        qmatch = _as_int(_first_present(order, ("QMatch", "matched_qty", "qmatch"), 0), "matched_qty")
        pre_order = _as_int(_first_present(order, ("pre_order", "nPreOrder"), 0), "pre_order")
        price = _as_str(_first_present(order, ("price", "szPrice"), "0"))
        cond = _as_str(_first_present(order, ("Cond", "time_in_force"), "0"))

        result = self.trade_app.Stock_CancelOrder(
            account_id,
            self.trade_date,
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

        return {"order_id": order_id, "com_result": _as_str(result)}

    def modify_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        order = self._order_from_payload(payload)
        account_id = self._account(order, stock=True)
        order_id = _as_str(order.get("order_id"))
        oid = _as_str(order.get("OID") or order.get("oid"))
        order_no = _as_str(order.get("OrderNo") or order.get("order_no"))
        symbol = _as_str(order.get("symbol") or order.get("StockID") or order.get("stock_id"))
        if not oid and not order_no:
            raise HuananError("order has no OID/OrderNo yet; wait for order callback or query orders first", 409)

        tt = _as_int(order.get("TT", 0), "TT")
        ot = _as_int(order.get("OT", 0), "OT")
        bs = _as_int(order.get("BS", 1), "BS")
        qty = _as_int(order.get("qty"), "qty")
        qcurrent = _as_int(_first_present(order, ("QCurrent", "current_qty", "qcurrent"), qty), "current_qty")
        qmatch = _as_int(_first_present(order, ("QMatch", "matched_qty", "qmatch"), 0), "matched_qty")
        pre_order = _as_int(_first_present(order, ("pre_order", "nPreOrder"), 0), "pre_order")

        new_price = _as_str(payload.get("price", ""))
        change_price = 1 if new_price != "" else 0
        new_pt = _as_str(_enum(payload.get("PT", payload.get("price_type")), PRICE_TYPE_TO_PT, 0, "PT"))
        new_cond = _as_str(_enum(payload.get("Cond", payload.get("time_in_force")), TIME_IN_FORCE_TO_COND, order.get("Cond", "0"), "Cond"))
        cond = _as_str(order.get("Cond", "0"))

        result = self.trade_app.Stock_ModifyOrder(
            account_id,
            self.trade_date,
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
            if "qty" in payload:
                self.orders[order_id]["qty"] = qty
                self.orders[order_id]["current_qty"] = qty

        return {"order_id": order_id, "com_result": _as_str(result)}

    def query_orders(self, force_query: int = 0, account_id: str = "") -> dict[str, Any]:
        account = account_id or self.selected_stock_account
        result = self.trade_app.Stock_QueryOrder(account, int(force_query))
        return {"account_id": account, "com_result": _as_str(result)}

    def query_trades(self, force_query: int = 0, account_id: str = "") -> dict[str, Any]:
        account = account_id or self.selected_stock_account
        result = self.trade_app.Stock_QueryMatch(account, int(force_query))
        return {"account_id": account, "com_result": _as_str(result)}

    def query_positions(self, force_query: int = 0, account_id: str = "") -> dict[str, Any]:
        account = account_id or self.selected_stock_account
        result = self.trade_app.Stock_QueryPosition(account, self.trade_date, int(force_query))
        return {"account_id": account, "com_result": _as_str(result)}

    def query_data(self, payload: dict[str, Any]) -> dict[str, Any]:
        api = _as_str(payload.get("api"))
        if not api:
            raise HuananError("api is required", 400)
        params = _as_str(payload.get("params", payload.get("param", "")))
        account = self._account(payload, stock=False)
        result = self.trade_app.MIX_QueryData(account, api, params)
        return {"account_id": account, "api": api, "params": params, "com_result": _as_str(result)}

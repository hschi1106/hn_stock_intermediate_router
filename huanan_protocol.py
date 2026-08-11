from __future__ import annotations

import re
from typing import Any


EVENT_NAMES = {
    1: "connection",
    10: "product_file",
    100: "report",
    101: "order_response",
    102: "trade_query",
    103: "account_query",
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
    "UPPER_LIMIT": 1,
    "LIMIT_UP": 1,
    "漲停": 1,
    "LOWER_LIMIT": 2,
    "LIMIT_DOWN": 2,
    "跌停": 2,
    "FLAT": 3,
    "REFERENCE": 3,
    "平盤": 3,
    "MKT": 4,
    "MARKET": 4,
    "市價": 4,
}

TIME_IN_FORCE_TO_COND = {
    "ROD": "0",
    "FOK": "1",
    "IOC": "2",
    0: "0",
    1: "1",
    2: "2",
}

TRADE_TYPE_TO_TT = {
    "REGULAR": 0,
    "NORMAL": 0,
    "一般": 0,
    "AFTER_HOURS_ODD_LOT": 1,
    "盤後零股": 1,
    "AFTER_HOURS": 2,
    "盤後": 2,
    "EMERGING": 5,
    "興櫃": 5,
    "INTRADAY_ODD_LOT": 7,
    "盤中零股": 7,
}

ORDER_TYPE_TO_OT = {
    "CASH": 0,
    "現股": 0,
    "MARGIN": 1,
    "融資": 1,
    "SHORT": 2,
    "融券": 2,
    "DAY_TRADE_MARGIN": 9,
    "信用當沖": 9,
    "DAY_TRADE_SELL_FIRST": 16,
    "現股當沖先賣": 16,
    "BORROWED_SELL": 17,
    "借券賣出": 17,
    "BORROWED_SELL_UNRESTRICTED": 18,
}

PAY_TYPE_TO_VALUE = {
    "BALANCE": 0,
    "CASH": 0,
    "餘額交割": 0,
    "TRADE_BY_TRADE": 1,
    "逐筆交割": 1,
}

_ESCAPED_VALUES = {
    "&bar;": "|",
    "&equ;": "=",
    "&lt;": "<",
    "&gt;": ">",
    "&amp;": "&",
}


def decode_value(value: str) -> str:
    for encoded, decoded in _ESCAPED_VALUES.items():
        value = value.replace(encoded, decoded)
    return value


def parse_response_records(response: str) -> list[dict[str, str]]:
    """Parse Hua Nan's angle-bracket and pipe-delimited response records."""
    if not response:
        return []

    records: list[dict[str, str]] = []
    for content in re.findall(r"<([^<>]+)>", response):
        content = content.strip()
        if not content or content.startswith("/"):
            continue

        record: dict[str, str] = {}
        for part in content.split("|"):
            if "=" not in part:
                continue
            key, value = part.split("=", 1)
            key = key.strip()
            if key:
                record[key] = decode_value(value.strip().strip("'\""))
        if record:
            records.append(record)
    return records


def split_response(response: str) -> tuple[dict[str, str], list[dict[str, str]]]:
    records = parse_response_records(response)
    if records and any(key in records[0] for key in ("rc", "cookie", "err", "msg", "count")):
        return records[0], records[1:]
    return {}, records


def response_cookie(response: str) -> str:
    metadata, _ = split_response(response)
    return metadata.get("cookie", "")


def broker_quantity_unit(trade_type: int) -> str:
    return "shares" if trade_type in {1, 5, 7} else "lots"


def normalize_order_action_record(record: dict[str, str]) -> dict[str, Any]:
    """Normalize event 101 new/modify/cancel output using the vendor appendix."""
    return {
        "PreOrder": _optional_int(record.get("F0")),
        "TradeDate": record.get("F1", ""),
        "OrderNo": record.get("F2", ""),
        "OID": record.get("F3", ""),
        "Mode": record.get("F4", ""),
        "Valid": record.get("F5", "") == "1",
        "Code": record.get("F6", ""),
        "CodeMsg": record.get("F7", ""),
    }


def normalize_order_query_record(record: dict[str, str]) -> dict[str, Any]:
    """Normalize Stock_QueryOrder event 102 output using the vendor appendix."""
    return {
        "account_id": record.get("F0", ""),
        "TradeDate": record.get("F1", ""),
        "TT": _optional_int(record.get("F2")),
        "OT": _optional_int(record.get("F3")),
        "BS": _optional_int(record.get("F4")),
        "StockID": record.get("F5", ""),
        "PT": _optional_int(record.get("F6")),
        "Price": record.get("F7", ""),
        "Qty": _optional_int(record.get("F8")),
        "OrderNo": record.get("F9", ""),
        "QMatch": _optional_int(record.get("F10")),
        "QCancel": _optional_int(record.get("F11")),
        "Status": record.get("F14", ""),
        "OID": record.get("F15", ""),
        "PreOrder": _optional_int(record.get("F16")),
        "QCurrent": _optional_int(record.get("F18")),
        "OrderStatus": record.get("F26", ""),
        "Code": record.get("F27", ""),
        "CodeMsg": record.get("F28", ""),
        "Cond": record.get("F30", ""),
        "raw_fields": record,
    }


def normalize_order_report_record(record: dict[str, str]) -> dict[str, Any]:
    """Normalize event 100 active order reports using the vendor appendix."""
    return {
        "account_id": record.get("F0", ""),
        "OP": record.get("F2", ""),
        "OrderNo": record.get("F5", ""),
        "TT": _optional_int(record.get("F6")),
        "OT": _optional_int(record.get("F7")),
        "StockID": record.get("F8", ""),
        "Price": record.get("F9", ""),
        "PT": _optional_int(record.get("F10")),
        "BS": _side_int(record.get("F11")),
        "Qty": _optional_int(record.get("F12")),
        "QMatch": _optional_int(record.get("F13")),
        "TradeDate": record.get("F14", ""),
        "ReportTime": record.get("F15", ""),
        "OID": record.get("F19", ""),
        "Cond": record.get("F28", ""),
        "ReportTimePrecise": record.get("F29", ""),
        "raw_fields": record,
    }


def normalize_position_record(record: dict[str, str]) -> dict[str, Any]:
    return {
        "trade_type": _optional_int(record.get("F0")),
        "symbol": record.get("F1", ""),
        "depository_previous": _optional_int(record.get("F2")),
        "depository_current": _optional_int(record.get("F3")),
        "depository_buy_ordered": _optional_int(record.get("F4")),
        "depository_buy_filled": _optional_int(record.get("F5")),
        "depository_sell_ordered": _optional_int(record.get("F6")),
        "depository_sell_filled": _optional_int(record.get("F7")),
        "margin_previous": _optional_int(record.get("F9")),
        "margin_current": _optional_int(record.get("F10")),
        "short_previous": _optional_int(record.get("F16")),
        "short_current": _optional_int(record.get("F17")),
        "odd_lot_previous": _optional_int(record.get("F23")),
        "odd_lot_current": _optional_int(record.get("F24")),
        "raw_fields": record,
    }


def normalize_trade_match_record(record: dict[str, str]) -> dict[str, Any]:
    return {
        "account_id": record.get("F0", ""),
        "trade_date": record.get("F1", ""),
        "trade_type": _optional_int(record.get("F2")),
        "symbol": record.get("F3", ""),
        "side": _side_code(record.get("F4")),
        "price_type": _optional_int(record.get("F5")),
        "price": record.get("F6", ""),
        "matched_qty": _optional_int(record.get("F7")),
        "matched_amount": _optional_int(record.get("F8")),
        "order_no": record.get("F9", ""),
        "match_date": record.get("F10", ""),
        "match_time": record.get("F11", ""),
        "oid": record.get("F14", ""),
        "exchange_match_seq": record.get("F15", ""),
        "data_source": record.get("F17", ""),
        "market_code": record.get("F18", ""),
        "match_time_precise": record.get("F20", ""),
        "raw_fields": record,
    }


def enum_value(value: Any, mapping: dict[Any, Any], default: Any, field_name: str) -> Any:
    if value is None or value == "":
        return default
    if value in mapping:
        return mapping[value]
    if isinstance(value, str):
        key = value.strip().upper()
        if key in mapping:
            return mapping[key]
        try:
            return int(key)
        except ValueError as exc:
            supported = ", ".join(sorted(str(item) for item in mapping if isinstance(item, str)))
            raise ValueError(f"unsupported {field_name}: {value}; supported values: {supported}") from exc
    return value


def _optional_int(value: str | None) -> int | None:
    if value in (None, ""):
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _side_code(value: str | None) -> str | None:
    if value == "1":
        return "B"
    if value == "2":
        return "S"
    return None


def _side_int(value: str | None) -> int | None:
    if value == "B":
        return 1
    if value == "S":
        return 2
    return _optional_int(value)

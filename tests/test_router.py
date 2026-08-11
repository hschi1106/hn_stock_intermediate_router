import unittest

from huanan import HuananError, HuananRouter


class FakeTradeApp:
    def __init__(self) -> None:
        self.new_order_args = None
        self.cancel_order_args = None
        self.modify_order_args = None
        self.force_terminated = False

    def Stock_NewOrder(self, *args):
        self.new_order_args = args
        return "<rc=1|cookie=7>"

    def Stock_CancelOrder(self, *args):
        self.cancel_order_args = args
        return "<rc=1|cookie=15>"

    def Stock_ModifyOrder(self, *args):
        self.modify_order_args = args
        return "<rc=1|cookie=16>"

    def Stock_QueryOrder(self, *args):
        return "<rc=1|cookie=11>"

    def Stock_QueryMatch(self, *args):
        return "<rc=1|cookie=12>"

    def Stock_QueryPosition(self, *args):
        return "<rc=1|cookie=13>"

    def MIX_QueryData(self, *args):
        return "<rc=1|cookie=14>"

    def ForceTerminate(self):
        self.force_terminated = True


class RouterTests(unittest.TestCase):
    def make_router(self) -> tuple[HuananRouter, FakeTradeApp]:
        router = HuananRouter("person", "password")
        router.selected_stock_account = "account"
        app = FakeTradeApp()
        router.trade_app = app
        return router, app

    @staticmethod
    def create_order_callback() -> dict[str, object]:
        return {
            "event_id": 101,
            "event": "order_response",
            "metadata": {"rc": "1", "cookie": "7"},
            "records": [
                {
                    "F0": "0",
                    "F1": "20260811",
                    "F2": "A12345",
                    "F3": "OID123",
                    "F4": "N",
                    "F5": "1",
                    "F6": "0",
                    "F7": "ok",
                }
            ],
        }

    def test_create_order_requires_action(self) -> None:
        router, _ = self.make_router()
        with self.assertRaisesRegex(HuananError, "action is required"):
            router.create_order({"symbol": "067397", "qty": 1, "price": "0.01", "price_type": "LMT"})

    def test_create_order_rejects_zero_quantity_before_com(self) -> None:
        router, app = self.make_router()
        with self.assertRaisesRegex(HuananError, "greater than zero"):
            router.create_order(
                {"action": "BUY", "symbol": "067397", "qty": 0, "price": "0.01", "price_type": "LMT"}
            )
        self.assertIsNone(app.new_order_args)

    def test_regular_quantity_is_lots_and_market_code_is_four(self) -> None:
        router, app = self.make_router()
        router.responses_by_cookie["7"] = self.create_order_callback()
        result = router.create_order(
            {"action": "BUY", "symbol": "067397", "qty": 1, "price_type": "MKT"}
        )
        self.assertEqual(result["quantity_unit"], "lots")
        self.assertEqual(result["side"], "B")
        self.assertEqual(result["status"], "accepted")
        self.assertEqual(result["symbol"], "067397")
        self.assertEqual(result["order_no"], "A12345")
        self.assertEqual(result["oid"], "OID123")
        self.assertEqual(app.new_order_args[7], 4)
        self.assertEqual(app.new_order_args[8], "0")
        self.assertEqual(result["cookie"], "7")

    def test_intraday_odd_lot_quantity_is_shares(self) -> None:
        router, _ = self.make_router()
        router.responses_by_cookie["7"] = self.create_order_callback()
        result = router.create_order(
            {
                "action": "BUY",
                "symbol": "067397",
                "qty": 1,
                "price": "0.01",
                "price_type": "LMT",
                "trade_type": "INTRADAY_ODD_LOT",
            }
        )
        self.assertEqual(result["quantity_unit"], "shares")

    def test_wait_zero_returns_cached_response(self) -> None:
        router, _ = self.make_router()
        router.responses_by_cookie["7"] = {"event_id": 102}
        self.assertEqual(router.wait_for_response("7", 0), {"event_id": 102})

    def test_query_positions_waits_and_returns_callback_event(self) -> None:
        router, _ = self.make_router()
        router.responses_by_cookie["13"] = {
            "event_id": 102,
            "event": "trade_query",
            "metadata": {"rc": "1", "cookie": "13"},
            "records": [{"F0": "", "F1": "067397", "F2": "268000", "F3": "268000"}],
        }

        result = router.query_positions(force_query=1, wait_ms=0)

        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["symbol"], "067397")
        self.assertEqual(result[0]["depository_previous"], 268000)

    def test_query_orders_timeout_raises_gateway_timeout(self) -> None:
        router, _ = self.make_router()

        with self.assertRaisesRegex(HuananError, "timed out waiting for broker callback") as ctx:
            router.query_orders(force_query=1, wait_ms=0)

        self.assertEqual(ctx.exception.status_code, 504)

    def test_query_data_accepts_wait_ms_from_payload(self) -> None:
        router, _ = self.make_router()
        router.responses_by_cookie["14"] = {
            "event_id": 103,
            "event": "account_query",
            "metadata": {"rc": "1", "cookie": "14"},
            "records": [{"F0": "ok"}],
        }

        result = router.query_data({"api": "eRTQuota", "params": "P0=067397", "wait_ms": 0})

        self.assertEqual(result["cookie"], "14")
        self.assertEqual(result["event_id"], 103)
        self.assertEqual(result["api"], "eRTQuota")

    def test_query_orders_returns_normalized_records(self) -> None:
        router, _ = self.make_router()
        router.responses_by_cookie["11"] = {
            "event_id": 102,
            "event": "trade_query",
            "metadata": {"rc": "1", "cookie": "11"},
            "records": [
                {
                    "F0": "9309-0158162",
                    "F1": "20260810",
                    "F2": "0",
                    "F3": "0",
                    "F4": "1",
                    "F5": "067397",
                    "F6": "0",
                    "F7": "52.3",
                    "F8": "1",
                    "F9": "A12345",
                    "F10": "0",
                    "F11": "0",
                    "F14": "N",
                    "F15": "OID123",
                    "F16": "0",
                    "F18": "1",
                    "F26": "queued",
                    "F27": "0",
                    "F28": "ok",
                    "F30": "R",
                }
            ],
        }

        result = router.query_orders(force_query=1, wait_ms=0)

        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["side"], "B")
        self.assertEqual(result[0]["symbol"], "067397")
        self.assertEqual(result[0]["order_no"], "A12345")
        self.assertEqual(result[0]["oid"], "OID123")
        self.assertEqual(result[0]["status"], "working")

    def test_query_trades_returns_normalized_records(self) -> None:
        router, _ = self.make_router()
        router.responses_by_cookie["12"] = {
            "event_id": 102,
            "event": "trade_query",
            "metadata": {"rc": "1", "cookie": "12"},
            "records": [
                {
                    "F0": "HNS_9309-0158162_1",
                    "F1": "20260811",
                    "F2": "0",
                    "F3": "00403A",
                    "F4": "1",
                    "F5": "0",
                    "F6": "9.93",
                    "F7": "1000",
                    "F8": "9930",
                    "F9": "N1643",
                    "F10": "20260811",
                    "F11": "121958",
                    "F14": "07312011000022851",
                    "F15": "3564187",
                    "F17": "RAPP",
                    "F18": "P",
                    "F19": "0",
                    "F20": "121958.696",
                }
            ],
        }

        result = router.query_trades(force_query=1, wait_ms=0)

        self.assertIsInstance(result, list)
        self.assertEqual(result[0]["account_id"], "HNS_9309-0158162_1")
        self.assertEqual(result[0]["side"], "B")
        self.assertEqual(result[0]["symbol"], "00403A")
        self.assertEqual(result[0]["price"], "9.93")
        self.assertEqual(result[0]["matched_qty"], 1000)
        self.assertEqual(result[0]["matched_amount"], 9930)
        self.assertEqual(result[0]["oid"], "07312011000022851")
        self.assertEqual(result[0]["exchange_match_seq"], "3564187")
        self.assertEqual(result[0]["data_source"], "RAPP")

    def test_cancel_order_waits_for_identifiers_before_calling_broker(self) -> None:
        router, app = self.make_router()
        order_id = "hn_20260811_0001"
        router.orders[order_id] = {
            "order_id": order_id,
            "account_id": "account",
            "OID": "",
            "OrderNo": "",
            "TradeDate": 20260811,
            "TT": 0,
            "OT": 0,
            "BS": 1,
            "symbol": "00403A",
            "qty": 1,
            "quantity_unit": "lots",
            "price": "9.12",
            "PT": 0,
            "PayType": 0,
            "Cond": "0",
            "current_qty": 1,
            "matched_qty": 0,
            "status": "accepted",
            "com_result": "<rc=1>",
        }
        router.responses_by_cookie["15"] = {
            "event_id": 101,
            "event": "order_response",
            "metadata": {"rc": "1", "cookie": "15"},
            "records": [
                {
                    "F0": "0",
                    "F1": "20260811",
                    "F2": "A12345",
                    "F3": "OID123",
                    "F4": "N",
                    "F5": "1",
                    "F6": "0",
                    "F7": "ok",
                }
            ],
        }

        def fake_wait_for_order_identifiers(target_order_id: str, timeout: float):
            router.orders[target_order_id]["OID"] = "OID123"
            router.orders[target_order_id]["OrderNo"] = "A12345"
            return dict(router.orders[target_order_id])

        router._wait_for_order_identifiers = fake_wait_for_order_identifiers  # type: ignore[method-assign]

        result = router.cancel_order({"order_id": order_id, "cancel_qty": 0, "wait_ms": 0})

        self.assertEqual(app.cancel_order_args[4], "OID123")
        self.assertEqual(app.cancel_order_args[5], "A12345")
        self.assertEqual(result["status"], "cancelled")

    def test_force_terminate_uses_bridge_force_terminate(self) -> None:
        router, app = self.make_router()
        router.connected = True
        router.logged_in = True
        router.stock_connected = True
        router.com_initialized = True

        router.force_terminate()

        self.assertTrue(app.force_terminated)
        self.assertFalse(router.connected)
        self.assertFalse(router.logged_in)
        self.assertFalse(router.stock_connected)
        self.assertFalse(router.com_initialized)


if __name__ == "__main__":
    unittest.main()

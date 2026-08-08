import unittest

from huanan import HuananError, HuananRouter


class FakeTradeApp:
    def __init__(self) -> None:
        self.new_order_args = None

    def Stock_NewOrder(self, *args):
        self.new_order_args = args
        return "<rc=1|cookie=7>"


class RouterTests(unittest.TestCase):
    def make_router(self) -> tuple[HuananRouter, FakeTradeApp]:
        router = HuananRouter("person", "password")
        router.selected_stock_account = "account"
        app = FakeTradeApp()
        router.trade_app = app
        return router, app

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
        result = router.create_order(
            {"action": "BUY", "symbol": "067397", "qty": 1, "price_type": "MKT"}
        )
        self.assertEqual(result["order"]["quantity_unit"], "lots")
        self.assertEqual(app.new_order_args[7], 4)
        self.assertEqual(app.new_order_args[8], "0")
        self.assertEqual(result["cookie"], "7")

    def test_intraday_odd_lot_quantity_is_shares(self) -> None:
        router, _ = self.make_router()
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
        self.assertEqual(result["order"]["quantity_unit"], "shares")

    def test_wait_zero_returns_cached_response(self) -> None:
        router, _ = self.make_router()
        router.responses_by_cookie["7"] = {"event_id": 102}
        self.assertEqual(router.wait_for_response("7", 0), {"event_id": 102})


if __name__ == "__main__":
    unittest.main()

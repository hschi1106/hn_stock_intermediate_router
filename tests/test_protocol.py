import unittest

from huanan_protocol import (
    PRICE_TYPE_TO_PT,
    broker_quantity_unit,
    normalize_order_action_record,
    normalize_position_record,
    split_response,
)


class ProtocolTests(unittest.TestCase):
    def test_market_price_type_is_vendor_value_four(self) -> None:
        self.assertEqual(PRICE_TYPE_TO_PT["MKT"], 4)

    def test_quantity_units_follow_trade_type(self) -> None:
        self.assertEqual(broker_quantity_unit(0), "lots")
        self.assertEqual(broker_quantity_unit(2), "lots")
        self.assertEqual(broker_quantity_unit(7), "shares")

    def test_general_response_is_split_from_records(self) -> None:
        metadata, records = split_response(
            "<rc=1|cookie=4|count=1><F0=0|F1=067397|F2=268000|F3=268000>"
        )
        self.assertEqual(metadata["cookie"], "4")
        self.assertEqual(records[0]["F1"], "067397")

    def test_order_action_record_uses_vendor_field_positions(self) -> None:
        record = normalize_order_action_record(
            {"F0": "1", "F1": "20260810", "F2": "X0001", "F3": "12345", "F5": "1"}
        )
        self.assertEqual(record["PreOrder"], 1)
        self.assertEqual(record["OrderNo"], "X0001")
        self.assertEqual(record["OID"], "12345")
        self.assertTrue(record["Valid"])

    def test_position_fields_match_vendor_appendix(self) -> None:
        record = normalize_position_record({"F0": "0", "F1": "067397", "F2": "268000", "F3": "268000"})
        self.assertEqual(record["symbol"], "067397")
        self.assertEqual(record["depository_previous"], 268000)
        self.assertEqual(record["depository_current"], 268000)


if __name__ == "__main__":
    unittest.main()

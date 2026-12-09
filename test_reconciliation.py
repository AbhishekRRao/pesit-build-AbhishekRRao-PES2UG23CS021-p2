
import unittest
from decimal import Decimal
from reconciliation import reconcile, parse_amount


class TestReconciliation(unittest.TestCase):

    def test_comma_amount(self):
        self.assertEqual(
            parse_amount("1,250"),
            Decimal("1250")
        )

    def test_exact_duplicate(self):

        expected = [
            {
                "shipment_id": "S1",
                "rider_id": "R1",
                "expected_amount": "500"
            }
        ]

        payment = {
            "shipment_id": "S1",
            "rider_id": "R1",
            "amount": "500",
            "mode": "CASH",
            "collected_at": "2026-12-05 15:00"
        }

        report = reconcile(
            expected,
            [payment, payment.copy()]
        )

        self.assertEqual(
            report["R1"]["collected"], 500
        )

        self.assertIn(
            "duplicate",
            report["R1"]["mismatches"][0]["reason"]
        )

    def test_missing_collection(self):

        expected = [
            {
                "shipment_id": "S1",
                "rider_id": "R1",
                "expected_amount": "500"
            }
        ]

        report = reconcile(expected, [])

        self.assertEqual(
            report["R1"]["difference"], 500
        )

        self.assertIn(
            "Missing collection",
            report["R1"]["mismatches"][0]["reason"]
        )

    def test_prepaid(self):

        expected = [
            {
                "shipment_id": "S1",
                "rider_id": "R1",
                "expected_amount": "0"
            }
        ]

        report = reconcile(expected, [])

        self.assertEqual(
            report["R1"]["mismatches"], []
        )

    def test_negative_collection(self):

        expected = [
            {
                "shipment_id": "S1",
                "rider_id": "R1",
                "expected_amount": "500"
            }
        ]

        payments = [
            {
                "shipment_id": "S1",
                "rider_id": "R1",
                "amount": "-200",
                "mode": "UPI",
                "collected_at": "2026-12-05 15:00"
            }
        ]

        report = reconcile(expected, payments)

        self.assertEqual(
            report["R1"]["collected"], 0
        )

    def test_wrong_rider(self):

        expected = [
            {
                "shipment_id": "S1",
                "rider_id": "R1",
                "expected_amount": "500"
            }
        ]

        payments = [
            {
                "shipment_id": "S1",
                "rider_id": "R2",
                "amount": "500",
                "mode": "CASH",
                "collected_at": "2026-12-05 15:00"
            }
        ]

        report = reconcile(expected, payments)

        self.assertEqual(
            report["R1"]["difference"], 500
        )

        self.assertEqual(
            report["R2"]["difference"], -500
        )

    def test_real_dataset(self):

        report = reconcile()

        self.assertEqual(len(report), 5)

        self.assertEqual(
            report["R2"]["difference"], 0
        )

        self.assertEqual(
            report["R2"]["mismatches"], []
        )

        # Rider R5 has offsetting discrepancies
        self.assertEqual(
            report["R5"]["difference"], 0
        )

        self.assertEqual(
            len(report["R5"]["mismatches"]), 2
        )


if __name__ == "__main__":
    unittest.main()

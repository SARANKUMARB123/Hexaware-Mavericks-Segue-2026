import unittest
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from billing import (
    Invoice,
    convert_timezone,
    next_working_day,
    find_invoice,
    invoice_details,
    sort_overdue
)


class TestBilling(unittest.TestCase):

    def setUp(self):
        self.invoice = Invoice(
            101, 5000, date(2026, 10, 20)
        )

        self.utc = datetime(
            2026, 12, 3, 20, 0,
            tzinfo=ZoneInfo("UTC")
        )

    def test_due_date(self):
        self.assertEqual(
            self.invoice.due_date(),
            date(2026, 11, 19)
        )

    def test_overdue(self):
        self.assertEqual(
            self.invoice.overdue_days(date(2026, 12, 3)),
            14
        )

    def test_due_today(self):
        self.assertEqual(
            self.invoice.overdue_days(date(2026, 11, 19)),
            0
        )

    def test_before_due(self):
        self.assertEqual(
            self.invoice.overdue_days(date(2026, 11, 18)),
            0
        )

    def test_leap_year(self):
        invoice = Invoice(1, 100, date(2024, 1, 30))

        self.assertEqual(
            invoice.due_date(),
            date(2024, 2, 29)
        )

    def test_kolkata_midnight(self):
        result = convert_timezone(self.utc, "Asia/Kolkata")

        self.assertEqual(
            result.replace(tzinfo=None),
            datetime(2026, 12, 4, 1, 30)
        )

    def test_new_york_winter(self):
        result = convert_timezone(
            self.utc, "America/New_York"
        )

        self.assertEqual(result.hour, 15)
        self.assertEqual(
            result.utcoffset(),
            timedelta(hours=-5)
        )

    def test_new_york_summer(self):
        summer = datetime(
            2026, 7, 1, 12,
            tzinfo=ZoneInfo("UTC")
        )

        result = convert_timezone(
            summer, "America/New_York"
        )

        self.assertEqual(result.hour, 8)
        self.assertEqual(
            result.utcoffset(),
            timedelta(hours=-4)
        )

    def test_round_trip(self):
        local = convert_timezone(self.utc, "Asia/Kolkata")

        self.assertEqual(
            convert_timezone(local, "UTC"),
            self.utc
        )

    def test_naive_timestamp(self):
        with self.assertRaises(ValueError):
            convert_timezone(datetime(2026, 12, 3), "UTC")

    def test_weekend(self):
        self.assertEqual(
            next_working_day(date(2026, 12, 4), []),
            date(2026, 12, 7)
        )

    def test_holiday(self):
        self.assertEqual(
            next_working_day(
                date(2026, 12, 4),
                [date(2026, 12, 7)]
            ),
            date(2026, 12, 8)
        )

    def test_find_invoice(self):
        self.assertEqual(
            find_invoice([self.invoice], 101),
            self.invoice
        )

    def test_missing_invoice(self):
        self.assertIsNone(
            find_invoice([self.invoice], 999)
        )

        self.assertEqual(
            invoice_details([self.invoice], 999),
            "Invoice not found"
        )

    def test_sorting(self):
        invoices = [
            self.invoice,
            Invoice(102, 8000, date(2026, 10, 20)),
            Invoice(103, 9000, date(2026, 11, 3)),
            Invoice(104, 4000, date(2026, 10, 25))
        ]

        result = sort_overdue(invoices, date(2026, 12, 3))

        self.assertEqual(
            [i.invoice_id for i in result],
            [102, 101, 104]
        )


if __name__ == "__main__":
    unittest.main()
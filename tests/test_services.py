import unittest
from unittest.mock import MagicMock
from app.errors import NotFound, PaymentError, ValidationError
from app.services import (BillingService, BookingService, MenuService,
                          PaymentService, ReportService, StudentService)
from tests.helpers import clock, fresh_db


class Base(unittest.TestCase):
    def setUp(self):
        self.db = fresh_db()
        self.students, self.menu = StudentService(self.db), MenuService(self.db)
        self.booking = BookingService(self.db, clock)
        self.shanto = self.students.add("Shanto", "2203086")
        self.lunch = self.menu.add_item("2026-12-05", "lunch", "Rice+Chicken")
        self.dinner = self.menu.add_item("2026-12-05", "dinner", "Rice+Fish")


class StudentTests(Base):
    def test_add_and_get(self):
        self.assertEqual(self.students.get(self.shanto["id"])["roll"], "2203086")
        self.assertEqual(len(self.students.list()), 1)

    def test_validation(self):
        with self.assertRaises(ValidationError):
            self.students.add("", "1")
        with self.assertRaises(ValidationError):
            self.students.add("A", "9", "vip")
        with self.assertRaises(ValidationError):
            self.students.add("Copy", "2203086")   # duplicate roll
        with self.assertRaises(NotFound):
            self.students.get(999)


class MenuTests(Base):
    def test_list_day(self):
        self.assertEqual(len(self.menu.list_day("2026-12-05")), 2)
        self.assertEqual(self.menu.list_day("2026-12-06"), [])

    def test_bad_date_and_missing_item(self):
        with self.assertRaises(ValidationError):
            self.menu.list_day("05/12/2026")
        with self.assertRaises(NotFound):
            self.menu.get(99)


class BookingTests(Base):
    def test_book_and_duplicate(self):
        b = self.booking.book(self.shanto["id"], self.lunch["id"])
        self.assertEqual(b["menu_id"], self.lunch["id"])
        with self.assertRaises(ValidationError):
            self.booking.book(self.shanto["id"], self.lunch["id"])

    def test_cannot_book_past(self):
        old = self.menu.add_item("2026-11-30", "lunch", "Old")
        with self.assertRaises(ValidationError):
            self.booking.book(self.shanto["id"], old["id"])

    def test_cancel_rules(self):
        b = self.booking.book(self.shanto["id"], self.lunch["id"])
        self.booking.cancel(b["id"])
        with self.assertRaises(NotFound):
            self.booking.cancel(b["id"])
        today = self.menu.add_item("2026-12-01", "lunch", "Today")
        t = self.booking.book(self.shanto["id"], today["id"])
        with self.assertRaises(ValidationError):
            self.booking.cancel(t["id"])

    def test_unknown_student(self):
        with self.assertRaises(NotFound):
            self.booking.book(99, self.lunch["id"])


class BillingTests(Base):
    def test_bill_uses_category_strategy(self):
        sch = self.students.add("Rafi", "2203001", "scholarship")
        for s in (self.shanto, sch):
            self.booking.book(s["id"], self.lunch["id"])
            self.booking.book(s["id"], self.dinner["id"])
        bills = BillingService(self.db)
        self.assertEqual(bills.bill(self.shanto["id"], "2026-12")["total"], 90)
        self.assertEqual(bills.bill(sch["id"], "2026-12")["total"], 45)

    def test_bad_month(self):
        with self.assertRaises(ValidationError):
            BillingService(self.db).bill(self.shanto["id"], "Dec")


class PaymentTests(Base):
    def setUp(self):
        super().setUp()
        self.booking.book(self.shanto["id"], self.lunch["id"])     # due 45
        self.gateway = MagicMock()
        self.gateway.pay.return_value = "TRX9"
        self.pay = PaymentService(self.db, self.gateway)

    def test_successful_payment_reduces_due(self):
        r = self.pay.pay(self.shanto["id"], "2026-12", 20, "01711112222")
        self.assertEqual((r["ref"], r["due"]), ("TRX9", 25.0))
        self.gateway.pay.assert_called_once_with("01711112222", 20.0)
        self.assertEqual(BillingService(self.db).bill(self.shanto["id"], "2026-12")["paid"], 20)

    def test_invalid_payments_never_reach_gateway(self):
        for amt, phone in [(0, "017"), ("abc", "017"), (999, "017"), (10, "")]:
            with self.assertRaises(ValidationError):
                self.pay.pay(self.shanto["id"], "2026-12", amt, phone)
        self.gateway.pay.assert_not_called()

    def test_gateway_failure_saves_nothing(self):
        self.gateway.pay.side_effect = PaymentError("down")
        with self.assertRaises(PaymentError):
            self.pay.pay(self.shanto["id"], "2026-12", 10, "017")
        self.assertEqual(BillingService(self.db).bill(self.shanto["id"], "2026-12")["paid"], 0)


class ReportTests(Base):
    def test_daily_counts_and_monthly_summary(self):
        other = self.students.add("Rafi", "2203001")
        self.booking.book(self.shanto["id"], self.lunch["id"])
        self.booking.book(other["id"], self.lunch["id"])
        rep = ReportService(self.db)
        self.assertEqual(rep.daily_counts("2026-12-05"), {"lunch": 2, "dinner": 0})
        gw = MagicMock()
        gw.pay.return_value = "T"
        PaymentService(self.db, gw).pay(self.shanto["id"], "2026-12", 45, "017")
        self.assertEqual(rep.monthly_summary("2026-12"),
                         {"month": "2026-12", "billed": 90.0, "collected": 45.0, "outstanding": 45.0})
        with self.assertRaises(ValidationError):
            rep.daily_counts("bad")

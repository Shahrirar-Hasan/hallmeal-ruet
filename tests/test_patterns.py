import unittest
from unittest.mock import MagicMock
from app.errors import PaymentError, ValidationError
from app.meals import Breakfast, Dinner, Lunch, MealFactory
from app.payment import BkashAdapter, FakeBkashSDK
from app.pricing import GuestPricing, RegularPricing, ScholarshipPricing, get_strategy


class FactoryTests(unittest.TestCase):
    def test_creates_correct_type_with_default_price(self):
        self.assertIsInstance(MealFactory.create("breakfast", "Egg", "2026-12-02"), Breakfast)
        self.assertEqual(MealFactory.create("LUNCH", "Rice", "2026-12-02").price, 45.0)
        self.assertIsInstance(MealFactory.create("dinner", "Dal", "2026-12-02"), Dinner)

    def test_custom_price_overrides_default(self):
        self.assertEqual(MealFactory.create("lunch", "Beef", "2026-12-02", 80).price, 80.0)

    def test_bad_inputs_rejected(self):
        for args in [("snack", "x", "d"), ("lunch", " ", "d"), ("lunch", "x", "d", -5)]:
            with self.assertRaises(ValidationError):
                MealFactory.create(*args)

    def test_lunch_class(self):
        self.assertEqual(Lunch("a", "d").meal_type, "lunch")


class StrategyTests(unittest.TestCase):
    def test_each_strategy(self):
        prices = [20, 45, 45]
        self.assertEqual(RegularPricing().total(prices), 110)
        self.assertEqual(ScholarshipPricing().total(prices), 55)
        self.assertEqual(GuestPricing().total(prices), 121)

    def test_lookup(self):
        self.assertIsInstance(get_strategy("scholarship"), ScholarshipPricing)
        with self.assertRaises(ValidationError):
            get_strategy("vip")


class AdapterTests(unittest.TestCase):
    def test_success_returns_reference(self):
        sdk = MagicMock()
        sdk.create_payment.return_value = {"trxID": "T1", "status": "Completed"}
        self.assertEqual(BkashAdapter(sdk).pay("01711112222", 50), "T1")
        sdk.create_payment.assert_called_once_with(msisdn="01711112222", amount_str="50.00")

    def test_failed_status_raises(self):
        sdk = MagicMock()
        sdk.create_payment.return_value = {"status": "Failed"}
        with self.assertRaises(PaymentError):
            BkashAdapter(sdk).pay("01711112222", 50)

    def test_network_error_wrapped(self):
        sdk = MagicMock()
        sdk.create_payment.side_effect = ConnectionError("down")
        with self.assertRaises(PaymentError):
            BkashAdapter(sdk).pay("01711112222", 50)

    def test_default_sdk(self):
        self.assertTrue(BkashAdapter().pay("01711112222", 10).startswith("TRX2222"))
        self.assertEqual(FakeBkashSDK().create_payment("0171111", "1.00")["status"], "Completed")

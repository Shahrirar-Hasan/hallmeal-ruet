import unittest
from unittest.mock import MagicMock
from app import create_app
from app.errors import PaymentError
from app.openapi import SPEC
from tests.helpers import clock


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.gateway = MagicMock()
        self.gateway.pay.return_value = "TRX1"
        self.c = create_app(gateway=self.gateway, clock=clock).test_client()

    def test_full_flow(self):
        s = self.c.post("/api/students", json={"name": "Shanto", "roll": "2203086"})
        self.assertEqual(s.status_code, 201)
        m = self.c.post("/api/menu", json={"day": "2026-12-05", "meal_type": "lunch", "item": "Rice"})
        b = self.c.post("/api/bookings", json={"student_id": s.json["id"], "menu_id": m.json["id"]})
        self.assertEqual(b.status_code, 201)
        self.assertEqual(self.c.get("/api/students").json[0]["name"], "Shanto")
        self.assertEqual(self.c.get("/api/menu?day=2026-12-05").json[0]["item"], "Rice")
        bill = self.c.get(f"/api/bills/{s.json['id']}?month=2026-12").json
        self.assertEqual(bill["due"], 45.0)
        p = self.c.post("/api/payments", json={"student_id": s.json["id"], "month": "2026-12",
                                               "amount": 45, "phone": "01711112222"})
        self.assertEqual(p.json["ref"], "TRX1")
        self.assertEqual(self.c.get("/api/reports/daily?day=2026-12-05").json, {"lunch": 1})
        self.assertEqual(self.c.get("/api/reports/monthly?month=2026-12").json["collected"], 45.0)
        self.assertEqual(self.c.delete(f"/api/bookings/{b.json['id']}").status_code, 204)

    def test_errors_map_to_status_codes(self):
        self.assertEqual(self.c.post("/api/students", json={}).status_code, 400)
        self.assertEqual(self.c.get("/api/bills/42?month=2026-12").status_code, 404)
        self.c.post("/api/students", json={"name": "A", "roll": "1"})
        self.c.post("/api/menu", json={"day": "2026-12-05", "meal_type": "lunch", "item": "x"})
        self.c.post("/api/bookings", json={"student_id": 1, "menu_id": 1})
        self.gateway.pay.side_effect = PaymentError("down")
        r = self.c.post("/api/payments", json={"student_id": 1, "month": "2026-12", "amount": 5, "phone": "017"})
        self.assertEqual(r.status_code, 502)

    def test_pages(self):
        self.assertIn(b"HallMeal", self.c.get("/").data)
        self.assertIn(b"swagger", self.c.get("/docs").data.lower())
        self.assertEqual(self.c.get("/openapi.json").json["info"]["title"], "HallMeal API")


class OpenApiContractTest(unittest.TestCase):
    """New-tool test: every route in the app must be documented in the OpenAPI spec."""
    def test_every_api_route_is_documented(self):
        app = create_app()
        for rule in app.url_map.iter_rules():
            if not rule.rule.startswith("/api/"):
                continue
            path = rule.rule.replace("<int:", "{").replace(">", "}")
            for method in rule.methods - {"HEAD", "OPTIONS"}:
                self.assertIn(method.lower(), SPEC["paths"].get(path, {}),
                              f"{method} {path} missing from openapi spec")

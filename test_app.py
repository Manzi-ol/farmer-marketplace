import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

class MarketTests(AppCase):
    def test_market_lists_produce(self):
        self.assertIn(b"Irish potatoes", self.c.get("/market").data)

    def test_order_total_and_stock(self):
        r = self.c.post("/order/1", data={"buyer": "Jean", "qty": "10"})
        self.assertEqual(r.status_code, 302)
        html = self.c.get("/market").data
        self.assertIn(b"290 available", html)
        self.assertIn(b"4,500.00", html)

    def test_order_above_stock_rejected(self):
        self.c.post("/order/1", data={"buyer": "Jean", "qty": "999"})
        self.assertIn(b"Only 300 available", self.c.get("/market").data)
        self.assertIn(b"300 available", self.c.get("/market").data)

    def test_buyer_required(self):
        self.c.post("/order/1", data={"buyer": "", "qty": "2"})
        self.assertIn(b"enter your name", self.c.get("/market").data)

    def test_farmer_profile(self):
        r = self.c.get("/farmers/1")
        self.assertIn(b"Aline", r.data)
        self.assertIn(b"Irish potatoes", r.data)

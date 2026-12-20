"""Currencies and Russian pages added for travel-deep-search. Fixture mode only, no web."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

BIN = Path(__file__).resolve().parent.parent
FIX = Path(__file__).resolve().parent / "fixtures"
URL = "https://engine.demo-resort.example/book"


def read(fixture, currency):
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "ev.jsonl"
        run = subprocess.run([sys.executable, str(BIN / "engine_reader.py"), "--candidate", "Demo",
                              "--url", URL, "--check-in", "2027-02-16", "--check-out", "2027-02-23",
                              "--guests", "3", "--page-timeout-s", "10", "--give-up-after-s", "20",
                              "--out", str(out), "--fixture", str(FIX / fixture), "--currency", currency],
                             capture_output=True, text=True)
        assert run.returncode == 0, run.stderr + run.stdout
        return json.loads(out.read_text().splitlines()[-1])


class CurrencyTest(unittest.TestCase):
    def test_thb_lowest_per_night_ignores_transfer_and_other_sites(self):
        r = read("priced-thb-en.html", "THB")
        self.assertEqual(r["kind"], "engine_price")
        self.assertEqual((r["price"], r["currency"], r["price_basis"]), (12450.0, "THB", "per_night"))
        self.assertNotIn("price_eur", r)
        self.assertEqual(r["dates_shown"]["check_in"], "2027-02-16")

    def test_usd_total_is_divided_by_nights_and_breakfast_line_skipped(self):
        r = read("priced-usd-en.html", "USD")
        self.assertEqual(r["kind"], "engine_price")
        self.assertEqual((r["price"], r["price_basis"]), (round(3231 / 7, 2), "per_night"))

    def test_rub_total_with_space_thousands_on_russian_page(self):
        r = read("priced-rub-ru.html", "RUB")
        self.assertEqual(r["kind"], "engine_price")
        self.assertEqual((r["price"], r["price_basis"]), (round(262300 / 7, 2), "per_night"))
        self.assertEqual(r["dates_shown"]["check_out"], "2027-02-23")

    def test_russian_no_rooms(self):
        r = read("no-rooms-ru.html", "RUB")
        self.assertEqual(r["kind"], "engine_no_rooms")

    def test_wrong_currency_finds_no_price(self):
        r = read("priced-thb-en.html", "EUR")
        self.assertEqual(r["kind"], "engine_unreadable")


if __name__ == "__main__":
    unittest.main()

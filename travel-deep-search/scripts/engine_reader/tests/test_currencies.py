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

    def test_glued_amounts_and_average_per_night_label(self):
        r = read("synxis-glued-thb.html", "THB")
        self.assertEqual(r["kind"], "engine_price")
        self.assertEqual((r["price"], r["price_basis"]), (8371.0, "per_night"))

    def test_child_fee_is_not_a_room_price(self):
        r = read("child-fee-no-rooms-en.html", "THB")
        self.assertEqual(r["kind"], "engine_no_rooms")

    def test_cloudflare_check_is_blocked(self):
        r = read("cloudflare-en.html", "USD")
        self.assertEqual(r["kind"], "engine_unreadable")
        self.assertTrue(r["reason"].startswith("blocked"))


class BookingLinkTest(unittest.TestCase):
    def test_tours_link_skipped_and_engine_host_preferred(self):
        sys.path.insert(0, str(BIN))
        import engine_reader as er
        page = er.page_from_html((FIX / "site-tours-then-engine.html").read_text(), "https://www.demo-resort.example/")
        link, _ = er.booking_link(page)
        self.assertTrue(link.startswith("https://be.synxis.com/"), link)

    def test_hoteliers_guru_dated_url(self):
        sys.path.insert(0, str(BIN))
        import engine_reader as er
        from datetime import date
        trip = er.Trip(check_in=date(2027, 2, 16), check_out=date(2027, 2, 23), guests=3)
        url = er.dated_url("https://ibe.hoteliers.guru/ibe/en/x?hotel_id=4510", trip, er.load_engines())
        for part in ("hotel_id=4510", "check_in=2027-02-16", "check_out=2027-02-23", "total_adult%5B%5D=3",
                     "/ibe/search-room-rate"):
            self.assertIn(part, url)


if __name__ == "__main__":
    unittest.main()

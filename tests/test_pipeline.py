import os
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.parser import extract_catalogue_links, extract_book_fields
from src.normalize import parse_price_gbp, parse_in_stock
from src.schema import BookRecord
from pydantic import ValidationError

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


def read_fixture(name):
    with open(os.path.join(FIXTURES, name), "r", encoding="utf-8") as f:
        return f.read()


class TestCatalogueParsing(unittest.TestCase):
    def test_extracts_absolute_book_links_and_next_url(self):
        html = read_fixture("sample_catalogue.html")
        page_url = "https://books.toscrape.com/catalogue/page-1.html"
        links, next_url = extract_catalogue_links(html, page_url)

        self.assertEqual(len(links), 2)
        # relative "../../a-light-in-the-attic_1000/index.html" must become absolute
        self.assertTrue(all(l.startswith("https://books.toscrape.com/") for l in links))
        self.assertIn("a-light-in-the-attic_1000", links[0])
        self.assertEqual(next_url, "https://books.toscrape.com/catalogue/page-2.html")


class TestBookExtraction(unittest.TestCase):
    def test_extracts_all_eight_raw_fields(self):
        html = read_fixture("sample_book_with_description.html")
        raw = extract_book_fields(
            html,
            product_url="https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
            source_page="https://books.toscrape.com/catalogue/page-1.html",
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )
        expected_keys = {"title", "product_url", "price_text", "availability_text",
                          "rating_text", "description", "source_page", "fetched_at"}
        self.assertEqual(set(raw.keys()), expected_keys)
        self.assertEqual(raw["title"], "A Light in the Attic")
        self.assertEqual(raw["price_text"], "£51.77")
        self.assertEqual(raw["rating_text"], "Three")
        self.assertIsNotNone(raw["description"])

    def test_missing_description_stores_none_not_invented_text(self):
        html = read_fixture("sample_book_no_description.html")
        raw = extract_book_fields(
            html,
            product_url="https://books.toscrape.com/catalogue/soumission_998/index.html",
            source_page="https://books.toscrape.com/catalogue/page-1.html",
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )
        self.assertIsNone(raw["description"])
        # extra whitespace around the title must be stripped
        self.assertEqual(raw["title"], "Soumission")


class TestNormalize(unittest.TestCase):
    def test_price_text_to_float(self):
        self.assertEqual(parse_price_gbp("£51.77"), 51.77)

    def test_price_text_missing_raises(self):
        with self.assertRaises(ValueError):
            parse_price_gbp("")

    def test_in_stock_detection(self):
        self.assertTrue(parse_in_stock("In stock (22 available)"))
        self.assertFalse(parse_in_stock("Out of stock"))


class TestSchemaValidation(unittest.TestCase):
    def test_valid_record_passes(self):
        record = BookRecord(
            title="A Light in the Attic",
            product_url="https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
            price_gbp=51.77,
            price_text="£51.77",
            in_stock=True,
            availability_text="In stock (22 available)",
            rating_text="Three",
            description=None,
            source_page="https://books.toscrape.com/catalogue/page-1.html",
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )
        self.assertEqual(record.price_gbp, 51.77)

    def test_blank_title_fails_validation(self):
        with self.assertRaises(ValidationError):
            BookRecord(
                title="   ",
                product_url="https://books.toscrape.com/catalogue/x/index.html",
                price_gbp=10.0,
                price_text="£10.00",
                in_stock=True,
                availability_text="In stock",
                source_page="https://books.toscrape.com/catalogue/page-1.html",
                fetched_at=datetime.now(timezone.utc).isoformat(),
            )

    def test_duplicate_urls_would_be_deduped_by_caller(self):
        # normalize_and_validate() in main.py is what enforces this using a set() of
        # canonical URLs; this test just documents the identity field it keys off of.
        r1 = BookRecord(
            title="A", product_url="https://books.toscrape.com/catalogue/a/index.html",
            price_gbp=1.0, price_text="£1.00", in_stock=True, availability_text="In stock",
            source_page="https://books.toscrape.com/catalogue/page-1.html",
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )
        r2 = BookRecord(
            title="A again", product_url="https://books.toscrape.com/catalogue/a/index.html",
            price_gbp=1.0, price_text="£1.00", in_stock=True, availability_text="In stock",
            source_page="https://books.toscrape.com/catalogue/page-2.html",
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )
        self.assertEqual(str(r1.product_url), str(r2.product_url))


if __name__ == "__main__":
    unittest.main()

"""
Run with: python -m src.main
Optional: INJECT_FAKE_BOOK_URL=1 python -m src.main   (Stage 5 failure test)
"""
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from urllib.parse import urlparse

from pydantic import ValidationError

from . import config
from .fetcher import fetch
from .normalize import parse_in_stock, parse_price_gbp
from .parser import extract_book_fields, extract_catalogue_links
from .schema import BookRecord


def _cache_hint_for_catalogue(page_num: int) -> str:
    return f"catalogue-page-{page_num}"


def _cache_hint_for_book(url: str) -> str:
    path = urlparse(url).path.strip("/")
    parts = [p for p in path.split("/") if p and p != "index.html"]
    slug = parts[-1] if parts else hashlib.md5(url.encode()).hexdigest()
    return f"book-{slug}"


def discover_book_urls():
    """Stage 2: walk the catalogue's own 'next' links for up to MAX_CATALOGUE_PAGES pages."""
    book_urls = []
    page_url = config.CATALOGUE_URL
    page_num = 1
    fetched_pages = 0
    cache_hits = 0

    while page_url and page_num <= config.MAX_CATALOGUE_PAGES:
        result = fetch(page_url, cache_hint=_cache_hint_for_catalogue(page_num))
        cache_hits += 1 if result.from_cache else 0
        fetched_pages += 0 if result.from_cache else 1

        if not result.ok:
            print(f"Catalogue page {page_num} failed to load ({result.error}); stopping discovery.")
            break

        links, next_url = extract_catalogue_links(result.html, page_url)
        book_urls.extend(links)
        page_url = next_url
        page_num += 1

    unique_urls = list(dict.fromkeys(book_urls))  # de-dupe, keep first-seen order
    print(f"catalogue_pages={page_num - 1} discovered={len(book_urls)} unique_urls={len(unique_urls)}")
    return unique_urls, fetched_pages, cache_hits


def scrape_books(book_urls):
    """Stage 3 + Stage 5: visit every book page; one bad page must not kill the run."""
    raw_records = []
    failed_pages = []
    fetched_count = 0
    cache_hits = 0

    for url in book_urls:
        result = fetch(url, cache_hint=_cache_hint_for_book(url))
        cache_hits += 1 if result.from_cache else 0
        fetched_count += 0 if result.from_cache else 1

        if not result.ok:
            failed_pages.append({"url": url, "reason": result.error or f"status {result.status_code}"})
            continue

        fetched_at = datetime.now(timezone.utc).isoformat()
        raw = extract_book_fields(result.html, product_url=url, source_page=url, fetched_at=fetched_at)
        raw_records.append(raw)

    print(f"detail_pages={len(book_urls)} ok={len(raw_records)} failed={len(failed_pages)}")
    return raw_records, failed_pages, fetched_count, cache_hits


def normalize_and_validate(raw_records):
    """Stage 4: clean it, check it against the schema, drop duplicates by canonical URL."""
    valid = []
    errors = []
    seen_urls = set()

    for raw in raw_records:
        try:
            if not raw.get("price_text"):
                raise ValueError("missing price_text")
            price_gbp = parse_price_gbp(raw["price_text"])
            in_stock = parse_in_stock(raw.get("availability_text"))

            record = BookRecord(
                **raw,
                price_gbp=price_gbp,
                in_stock=in_stock,
            )
        except (ValidationError, ValueError) as exc:
            errors.append({"record": raw, "reason": str(exc)})
            continue

        canonical = str(record.product_url)
        if canonical in seen_urls:
            continue  # idempotency: never store the same book twice
        seen_urls.add(canonical)
        valid.append(record.model_dump(mode="json"))

    return valid, errors


def main():
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    start = time.time()
    started_at = datetime.now(timezone.utc).isoformat()

    book_urls, catalogue_fetched, catalogue_cache_hits = discover_book_urls()

    if os.environ.get("INJECT_FAKE_BOOK_URL") == "1":
        book_urls.append("https://books.toscrape.com/catalogue/this-book-does-not-exist_9999/index.html")
        print("Injected one fake book URL on purpose, for the Stage 5 failure test.")

    raw_records, failed_pages, detail_fetched, detail_cache_hits = scrape_books(book_urls)
    valid_records, invalid_records = normalize_and_validate(raw_records)

    with open(os.path.join(config.OUTPUT_DIR, "books.json"), "w", encoding="utf-8") as f:
        json.dump(valid_records, f, indent=2)

    with open(os.path.join(config.OUTPUT_DIR, "errors.json"), "w", encoding="utf-8") as f:
        json.dump(invalid_records, f, indent=2)

    duration = round(time.time() - start, 2)
    report = {
        "started_at": started_at,
        "duration_seconds": duration,
        "catalogue_pages_fetched": catalogue_fetched,
        "catalogue_pages_from_cache": catalogue_cache_hits,
        "detail_pages_fetched": detail_fetched,
        "detail_pages_from_cache": detail_cache_hits,
        "book_urls_discovered": len(book_urls),
        "valid_records": len(valid_records),
        "invalid_records": len(invalid_records),
        "failed_pages": len(failed_pages),
        "failed_page_details": failed_pages,
    }
    with open(os.path.join(config.OUTPUT_DIR, "run-report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

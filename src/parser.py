"""
Stage 2 & Stage 3: turn saved HTML into raw fields.

Selectors are aimed at the product area of the page, not the whole document,
so a second price/button appearing elsewhere on the page won't confuse them.
"""
from urllib.parse import urljoin

from bs4 import BeautifulSoup


def extract_catalogue_links(html: str, page_url: str):
    """Return (book_urls, next_url) for one catalogue page."""
    soup = BeautifulSoup(html, "html.parser")
    listing = soup.select_one("ol.row") or soup

    book_urls = []
    for article in listing.select("article.product_pod"):
        link = article.select_one("h3 a")
        if link and link.get("href"):
            book_urls.append(urljoin(page_url, link["href"]))

    next_link = soup.select_one("li.next a")
    next_url = urljoin(page_url, next_link["href"]) if (next_link and next_link.get("href")) else None

    return book_urls, next_url


def extract_book_fields(html: str, product_url: str, source_page: str, fetched_at: str) -> dict:
    """Return the raw (un-normalized) record for one book detail page."""
    soup = BeautifulSoup(html, "html.parser")
    main = soup.select_one("div.product_main") or soup

    title_el = main.select_one("h1")
    title = title_el.get_text(strip=True) if title_el else None

    price_el = main.select_one("p.price_color")
    price_text = price_el.get_text(strip=True) if price_el else None

    avail_el = main.select_one("p.availability")
    availability_text = avail_el.get_text(strip=True) if avail_el else None

    rating_el = main.select_one("p.star-rating")
    rating_text = None
    if rating_el:
        rating_words = [c for c in rating_el.get("class", []) if c != "star-rating"]
        rating_text = rating_words[0] if rating_words else None

    description = None
    desc_heading = soup.select_one("#product_description")
    if desc_heading:
        desc_p = desc_heading.find_next_sibling("p")
        if desc_p:
            description = desc_p.get_text(strip=True)
    # Some books genuinely have no description section at all -> stays None (null in JSON),
    # never invented.

    return {
        "title": title,
        "product_url": product_url,
        "price_text": price_text,
        "availability_text": availability_text,
        "rating_text": rating_text,
        "description": description,
        "source_page": source_page,
        "fetched_at": fetched_at,
    }

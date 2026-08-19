# The Polite Scraper — Books to Scrape

A small scraping pipeline: downloads the first 3 catalogue pages of
[Books to Scrape](https://books.toscrape.com/), visits all 60 book pages, turns the
HTML into clean, schema-checked JSON, survives a broken page without crashing, and
ends every run with an honest report.

>  the numbers in the "Sample run report" section below are
> placeholders. Run the scraper yourself, then paste your *real* `output/run-report.json`
> in here. This code was built and unit-tested against local HTML fixtures (see `tests/`),
> not against the live site, so run it and watch the checkpoints for yourself before you
> trust it.

## Target classification

- **Site:** `books.toscrape.com`
- **Why:** it's a sandbox explicitly built for people to practice scraping on — see the
  site's own front page.
- **Scope:** the first 3 catalogue pages only (≈60 books), fetched once and cached.
- **robots.txt result:** run `python -m src.check_robots` and paste the output here.
- **Data collected:** title, price, availability, star rating, description, and the page
  it came from — all fields the site already renders in plain HTML.

I will not reuse this code on another site without checking its rules and terms first.

## Setup & run

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m src.check_robots       # Stage 0 — read robots.txt once
python -m src.main               # Stages 1–5 — full run

# Stage 5 failure test: run with one deliberately fake book URL added
INJECT_FAKE_BOOK_URL=1 python -m src.main

# Unit tests (no network needed — run against local fixtures)
python -m unittest tests/test_pipeline.py -v
```

Outputs land in `output/`:
- `books.json` — validated records (should be exactly 60 on a clean run)
- `errors.json` — records that failed schema validation, with a reason
- `run-report.json` — counts, cache hits, failures, duration

## Record schema

| Field | Type | Notes |
|---|---|---|
| `title` | string | required, non-blank |
| `product_url` | URL | required — this is the record's canonical identity |
| `price_gbp` | float | normalized from `price_text`, e.g. `"£51.77"` → `51.77` |
| `price_text` | string | raw value, kept alongside the normalized one |
| `in_stock` | bool | derived from `availability_text` |
| `availability_text` | string | raw text, e.g. `"In stock (22 available)"` |
| `rating_text` | string \| null | e.g. `"Three"` |
| `description` | string \| null | `null` when the page has none — never invented |
| `source_page` | URL | the catalogue page this book was discovered on |
| `fetched_at` | string (ISO 8601) | provenance timestamp |

## Politeness rules

- Every real request sends an honest `User-Agent` naming this project and a repo link
  (see `src/config.py` — update the placeholder link before you publish).
- Every request has a 10s timeout — nothing waits forever.
- At least 500ms between real requests to the site; cached pages never touch the network.
- Status code is checked before anything else happens to a response.
- `404` / `403` are never retried. `5xx` and timeouts get exactly one retry, then the
  page is logged as failed and the run moves on.
- Development reads from `cache/` — the site is only asked once per page while iterating.

## Sample run report

```json
[PASTE YOUR REAL output/run-report.json HERE AFTER RUNNING]
```

## Honest limitation

[Fill in after you've actually run this — e.g. note anything the selectors don't
handle yet, or any part of Books to Scrape's HTML that surprised you.]

## Why no browser was needed

Books to Scrape renders all of its data — title, price, stock, rating, description —
directly in the HTML the server sends on first request. There's nothing loaded
afterward by JavaScript, so a full browser (Playwright, etc.) would only add startup
cost and memory for no extra data.

## Ethics note

Use an official API when one exists instead of scraping. Never bypass logins,
paywalls, or explicit blocks. Collect only the fields you actually need, cache
aggressively so the site is asked as few times as possible, and identify yourself
honestly in every request.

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
 Push-Location "D:\Coding\FLYRANK\ASSIGNMENT 5\FlyRank-Assignment-5"; python -m unittest tests/test_pipeline.py -v; Pop-Location
test_extracts_all_eight_raw_fields (tests.test_pipeline.TestBookExtraction.test_extracts_all_eight_raw_fields) ... ok
test_missing_description_stores_none_not_invented_text (tests.test_pipeline.TestBookExtraction.test_missing_description_stores_none_not_invented_text) ... ok
test_extracts_absolute_book_links_and_next_url (tests.test_pipeline.TestCatalogueParsing.test_extracts_absolute_book_links_and_next_url) ... ok
test_in_stock_detection (tests.test_pipeline.TestNormalize.test_in_stock_detection) ... ok
test_price_text_missing_raises (tests.test_pipeline.TestNormalize.test_price_text_missing_raises) ... ok
test_price_text_to_float (tests.test_pipeline.TestNormalize.test_price_text_to_float) ... ok
test_blank_title_fails_validation (tests.test_pipeline.TestSchemaValidation.test_blank_title_fails_validation) ... ok
test_duplicate_urls_would_be_deduped_by_caller (tests.test_pipeline.TestSchemaValidation.test_duplicate_urls_would_be_deduped_by_caller) ... ok
test_valid_record_passes (tests.test_pipeline.TestSchemaValidation.test_valid_record_passes) ... ok

----------------------------------------------------------------------
Ran 9 tests in 0.118s

OK
PS D:\Coding\FLYRANK\ASSIGNMENT 5\FlyRank-Assignment-5> Set-Location "D:\Coding\FLYRANK\ASSIGNMENT 5\FlyRank-Assignment-5"; python -m src.main
FETCH      https://books.toscrape.com/catalogue/page-1.html  status=200  (50469 bytes)
FETCH      https://books.toscrape.com/catalogue/page-2.html  status=200  (50877 bytes)
FETCH      https://books.toscrape.com/catalogue/page-3.html  status=200  (51374 bytes)
catalogue_pages=3 discovered=60 unique_urls=60
FETCH      https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html  status=200  (9279 bytes)
FETCH      https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html  status=200  (10918 bytes)
FETCH      https://books.toscrape.com/catalogue/soumission_998/index.html  status=200  (12431 bytes)
FETCH      https://books.toscrape.com/catalogue/sharp-objects_997/index.html  status=200  (14847 bytes)
FETCH      https://books.toscrape.com/catalogue/sapiens-a-brief-history-of-humankind_996/index.html  status=200  (17026 bytes)
FETCH      https://books.toscrape.com/catalogue/the-requiem-red_995/index.html  status=200  (16468 bytes)
FETCH      https://books.toscrape.com/catalogue/the-dirty-little-secrets-of-getting-your-dream-job_994/index.html  status=200  (19806 bytes)
FETCH      https://books.toscrape.com/catalogue/the-coming-woman-a-novel-based-on-the-life-of-the-infamous-feminist-victoria-woodhull_993/index.html  status=200  (23375 bytes)
FETCH      https://books.toscrape.com/catalogue/the-boys-in-the-boat-nine-americans-and-their-epic-quest-for-gold-at-the-1936-berlin-olympics_992/index.html  status=200  (20872 bytes)
FETCH      https://books.toscrape.com/catalogue/the-black-maria_991/index.html  status=200  (22698 bytes)
FETCH      https://books.toscrape.com/catalogue/starving-hearts-triangular-trade-trilogy-1_990/index.html  status=200  (19216 bytes)
FETCH      https://books.toscrape.com/catalogue/shakespeares-sonnets_989/index.html  status=200  (18441 bytes)
FETCH      https://books.toscrape.com/catalogue/set-me-free_988/index.html  status=200  (18286 bytes)
FETCH      https://books.toscrape.com/catalogue/scott-pilgrims-precious-little-life-scott-pilgrim-1_987/index.html  status=200  (18760 bytes)
FETCH      https://books.toscrape.com/catalogue/rip-it-up-and-start-again_986/index.html  status=200  (18360 bytes)
FETCH      https://books.toscrape.com/catalogue/our-band-could-be-your-life-scenes-from-the-american-indie-underground-1981-1991_985/index.html  status=200  (18795 bytes)
FETCH      https://books.toscrape.com/catalogue/olio_984/index.html  status=200  (19527 bytes)
FETCH      https://books.toscrape.com/catalogue/mesaerion-the-best-science-fiction-stories-1800-1849_983/index.html  status=200  (19954 bytes)
FETCH      https://books.toscrape.com/catalogue/libertarianism-for-beginners_982/index.html  status=200  (18956 bytes)
FETCH      https://books.toscrape.com/catalogue/its-only-the-himalayas_981/index.html  status=200  (19362 bytes)
FETCH      https://books.toscrape.com/catalogue/in-her-wake_980/index.html  status=200  (18707 bytes)
FETCH      https://books.toscrape.com/catalogue/how-music-works_979/index.html  status=200  (19635 bytes)
FETCH      https://books.toscrape.com/catalogue/foolproof-preserving-a-guide-to-small-batch-jams-jellies-pickles-condiments-and-more-a-foolproof-guide-to-making-small-batch-jams-jellies-pickles-condiments-and-more_978/index.html  status=200  (19609 bytes)
FETCH      https://books.toscrape.com/catalogue/chase-me-paris-nights-2_977/index.html  status=200  (19093 bytes)
FETCH      https://books.toscrape.com/catalogue/black-dust_976/index.html  status=200  (18533 bytes)
FETCH      https://books.toscrape.com/catalogue/birdsong-a-story-in-pictures_975/index.html  status=200  (18408 bytes)
FETCH      https://books.toscrape.com/catalogue/americas-cradle-of-quarterbacks-western-pennsylvanias-football-factory-from-johnny-unitas-to-joe-montana_974/index.html  status=200  (20336 bytes)
FETCH      https://books.toscrape.com/catalogue/aladdin-and-his-wonderful-lamp_973/index.html  status=200  (21091 bytes)
FETCH      https://books.toscrape.com/catalogue/worlds-elsewhere-journeys-around-shakespeares-globe_972/index.html  status=200  (21781 bytes)
FETCH      https://books.toscrape.com/catalogue/wall-and-piece_971/index.html  status=200  (18018 bytes)
FETCH      https://books.toscrape.com/catalogue/the-four-agreements-a-practical-guide-to-personal-freedom_970/index.html  status=200  (18132 bytes)
FETCH      https://books.toscrape.com/catalogue/the-five-love-languages-how-to-express-heartfelt-commitment-to-your-mate_969/index.html  status=200  (19289 bytes)
FETCH      https://books.toscrape.com/catalogue/the-elephant-tree_968/index.html  status=200  (18811 bytes)
FETCH      https://books.toscrape.com/catalogue/the-bear-and-the-piano_967/index.html  status=200  (17992 bytes)
FETCH      https://books.toscrape.com/catalogue/sophies-world_966/index.html  status=200  (18632 bytes)
FETCH      https://books.toscrape.com/catalogue/penny-maybe_965/index.html  status=200  (17010 bytes)
FETCH      https://books.toscrape.com/catalogue/maude-1883-1993she-grew-up-with-the-country_964/index.html  status=200  (19216 bytes)
FETCH      https://books.toscrape.com/catalogue/in-a-dark-dark-wood_963/index.html  status=200  (18098 bytes)
FETCH      https://books.toscrape.com/catalogue/behind-closed-doors_962/index.html  status=200  (18767 bytes)
FETCH      https://books.toscrape.com/catalogue/you-cant-bury-them-all-poems_961/index.html  status=200  (20803 bytes)
FETCH      https://books.toscrape.com/catalogue/slow-states-of-collapse-poems_960/index.html  status=200  (19846 bytes)
FETCH      https://books.toscrape.com/catalogue/reasons-to-stay-alive_959/index.html  status=200  (19186 bytes)
FETCH      https://books.toscrape.com/catalogue/private-paris-private-10_958/index.html  status=200  (18681 bytes)
FETCH      https://books.toscrape.com/catalogue/higherselfie-wake-up-your-life-free-your-soul-find-your-tribe_957/index.html  status=200  (20012 bytes)
FETCH      https://books.toscrape.com/catalogue/without-borders-wanderlove-1_956/index.html  status=200  (19775 bytes)
FETCH      https://books.toscrape.com/catalogue/when-we-collided_955/index.html  status=200  (17981 bytes)
FETCH      https://books.toscrape.com/catalogue/we-love-you-charlie-freeman_954/index.html  status=200  (19326 bytes)
FETCH      https://books.toscrape.com/catalogue/untitled-collection-sabbath-poems-2014_953/index.html  status=200  (19629 bytes)
FETCH      https://books.toscrape.com/catalogue/unseen-city-the-majesty-of-pigeons-the-discreet-charm-of-snails-other-wonders-of-the-urban-wilderness_952/index.html  status=200  (20829 bytes)
FETCH      https://books.toscrape.com/catalogue/unicorn-tracks_951/index.html  status=200  (18920 bytes)
FETCH      https://books.toscrape.com/catalogue/unbound-how-eight-technologies-made-us-human-transformed-society-and-brought-our-world-to-the-brink_950/index.html  status=200  (20317 bytes)
FETCH      https://books.toscrape.com/catalogue/tsubasa-world-chronicle-2-tsubasa-world-chronicle-2_949/index.html  status=200  (17968 bytes)
FETCH      https://books.toscrape.com/catalogue/throwing-rocks-at-the-google-bus-how-growth-became-the-enemy-of-prosperity_948/index.html  status=200  (22294 bytes)
FETCH      https://books.toscrape.com/catalogue/this-one-summer_947/index.html  status=200  (18552 bytes)
FETCH      https://books.toscrape.com/catalogue/thirst_946/index.html  status=200  (19049 bytes)
FETCH      https://books.toscrape.com/catalogue/the-torch-is-passed-a-harding-family-story_945/index.html  status=200  (25449 bytes)
FETCH      https://books.toscrape.com/catalogue/the-secret-of-dreadwillow-carse_944/index.html  status=200  (19419 bytes)
FETCH      https://books.toscrape.com/catalogue/the-pioneer-woman-cooks-dinnertime-comfort-classics-freezer-food-16-minute-meals-and-other-delicious-ways-to-solve-supper_943/index.html  status=200  (22024 bytes)
FETCH      https://books.toscrape.com/catalogue/the-past-never-ends_942/index.html  status=200  (19106 bytes)
FETCH      https://books.toscrape.com/catalogue/the-natural-history-of-us-the-fine-art-of-pretending-2_941/index.html  status=200  (19309 bytes)
detail_pages=60 ok=60 failed=0
{
  "started_at": "2026-08-19T11:04:34.369407+00:00",
  "duration_seconds": 164.95,
  "catalogue_pages_fetched": 3,
  "catalogue_pages_from_cache": 0,
  "detail_pages_fetched": 60,
  "detail_pages_from_cache": 0,
  "book_urls_discovered": 60,
  "valid_records": 60,
  "invalid_records": 0,
  "failed_pages": 0,
  "failed_page_details": []
}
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

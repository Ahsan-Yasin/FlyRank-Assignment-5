import os

BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = "https://books.toscrape.com/catalogue/page-1.html"
MAX_CATALOGUE_PAGES = 3

# Say who you are. Replace YOUR_USERNAME/YOUR_REPO with your real repo link
# before you publish this, so a site owner who sees this in their logs can
# find out who's knocking.
USER_AGENT = "FlyRankInternshipA9/1.0 (+https://github.com/YOUR_USERNAME/YOUR_REPO)"

TIMEOUT_SECONDS = 10
DELAY_SECONDS = 0.75          # politeness delay between REAL (non-cached) requests
MAX_RETRIES = 1                # one retry, and only for timeouts / 5xx

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(_PROJECT_ROOT, "cache")
OUTPUT_DIR = os.path.join(_PROJECT_ROOT, "output")

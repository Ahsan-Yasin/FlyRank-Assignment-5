"""Stage 0: request robots.txt once and print what it says.
Run with: python -m src.check_robots
Paste the printed result into the README's Target classification section."""
import requests

from . import config


def main():
    url = "https://books.toscrape.com/robots.txt"
    try:
        resp = requests.get(url, headers={"User-Agent": config.USER_AGENT}, timeout=config.TIMEOUT_SECONDS)
        print(f"GET {url} -> {resp.status_code}")
        if resp.status_code == 200 and resp.text.strip():
            print(resp.text)
        else:
            print("(no robots.txt content found / non-200 status - treat as 'no robots file found',"
                  " not as blanket permission)")
    except Exception as exc:
        print(f"GET {url} -> failed: {exc}")


if __name__ == "__main__":
    main()

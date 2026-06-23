"""
Fetches a company's homepage and extracts a short text description.

Respects robots.txt, identifies itself with a real User-Agent, applies a
polite delay between requests, and never raises an exception out to the
caller - any failure (dead site, blocked, timeout, no description found)
returns None instead of crashing the pipeline.
"""

import time
import urllib.robotparser
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

USER_AGENT = "LeadGenOpenerBot/1.0 (+https://github.com/your-username/lead-gen-agent)"
REQUEST_TIMEOUT_SECONDS = 8
POLITE_DELAY_SECONDS = 1.0


def _is_scraping_allowed(url: str) -> bool:
    """Check the site's robots.txt to see if we're allowed to fetch this URL."""
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(robots_url)
    try:
        parser.read()
    except Exception:
        # If robots.txt can't be fetched (missing, site down, etc.),
        # default to allowing the fetch - most small business sites
        # don't even have a robots.txt file.
        return True

    return parser.can_fetch(USER_AGENT, url)


def fetch_company_description(url: str) -> str | None:
    """
    Fetch a company's homepage and return a short description, or None
    if the page can't be fetched or no description can be found.
    """
    if not _is_scraping_allowed(url):
        return None

    headers = {"User-Agent": USER_AGENT}

    try:
        response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
    except requests.RequestException:
        # Covers: dead domains, timeouts, connection refused, 404/500
        # errors, etc. We don't crash - we just report "no description".
        return None
    finally:
        # Be polite to the server regardless of success or failure.
        time.sleep(POLITE_DELAY_SECONDS)

    soup = BeautifulSoup(response.text, "html.parser")

    meta_description = soup.find("meta", attrs={"name": "description"})
    if meta_description and meta_description.get("content"):
        return meta_description["content"].strip()[:300]

    first_paragraph = soup.find("p")
    if first_paragraph and first_paragraph.get_text(strip=True):
        return first_paragraph.get_text(strip=True)[:300]

    return None

"""Polite, robots.txt-aware scraper for a paginated job board."""
import time
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
from bs4 import BeautifulSoup

USER_AGENT = "JobAnalysisBot/1.0 (educational project)"


class RobotsGuard:
    def __init__(self, base_url: str):
        parts = urlparse(base_url)
        self.robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
        self.rp = RobotFileParser()
        self.rp.set_url(self.robots_url)
        self.rp.read()
        self.delay = self.rp.crawl_delay(USER_AGENT) or 1

    def allowed(self, url: str) -> bool:
        return self.rp.can_fetch(USER_AGENT, url)


def parse_page(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "lxml")
    rows = []
    for card in soup.select("div.job-card"):
        get = lambda sel: (card.select_one(sel).get_text(" ", strip=True)
                           if card.select_one(sel) else None)
        rows.append({"title": get(".job-title"), "company": get(".company"),
                     "location": get(".location"), "posted": get(".posted"),
                     "skills": get(".skills")})
    return rows


def scrape(start_url: str, max_pages: int = 20) -> pd.DataFrame:
    guard = RobotsGuard(start_url)
    print(f"[robots] {guard.robots_url} | crawl-delay={guard.delay}s")
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT

    rows, url, seen = [], start_url, set()
    while url and url not in seen and len(seen) < max_pages:
        if not guard.allowed(url):
            print(f"[robots] DISALLOWED, skipping: {url}")
            break
        seen.add(url)
        resp = session.get(url, timeout=10)
        resp.raise_for_status()
        page_rows = parse_page(resp.text)
        print(f"[scrape] {url} -> {len(page_rows)} jobs")
        rows.extend(page_rows)
        nxt = BeautifulSoup(resp.text, "lxml").select_one("a[rel=next]")
        url = urljoin(url, nxt["href"]) if nxt else None
        time.sleep(guard.delay)  # be polite
    return pd.DataFrame(rows)

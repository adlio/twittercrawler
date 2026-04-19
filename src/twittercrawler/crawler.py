from __future__ import annotations

import json
from dataclasses import asdict
from typing import Protocol
from urllib.parse import quote_plus

from botasaurus.browser import Driver, browser

from twittercrawler.extractors import extract_tweets
from twittercrawler.models import CrawlResult, SearchQuery, Tweet


class DriverLike(Protocol):
    page_html: str

    def get(self, url: str) -> None: ...
    def scroll_to_bottom(self) -> None: ...
    def sleep(self, seconds: float) -> None: ...


class TwitterSearchCrawler:
    def __init__(self, base_url: str = "https://x.com") -> None:
        self.base_url = base_url.rstrip("/")

    def build_search_url(self, query: SearchQuery) -> str:
        q = quote_plus(query.to_search_operators())
        mode = query.mode.lower()
        url = f"{self.base_url}/search?q={q}&src=typed_query"
        if mode == "latest":
            url += "&f=live"
        elif mode not in {"top", "latest"}:
            raise ValueError(f"Unsupported crawl mode: {query.mode}")
        return url

    def crawl_with_driver(
        self,
        driver: DriverLike,
        query: SearchQuery,
        *,
        scroll_rounds: int = 0,
        scroll_pause_seconds: float = 1.0,
    ) -> CrawlResult:
        driver.get(self.build_search_url(query))
        tweets_by_id: dict[str, Tweet] = {}
        self._collect_page(driver.page_html, tweets_by_id)
        for _ in range(scroll_rounds):
            driver.scroll_to_bottom()
            driver.sleep(scroll_pause_seconds)
            self._collect_page(driver.page_html, tweets_by_id)
        tweets = list(tweets_by_id.values())
        return CrawlResult(query=query, tweets=tweets)

    def _collect_page(self, html: str, tweets_by_id: dict[str, Tweet]) -> None:
        for tweet in extract_tweets(html, base_url=self.base_url):
            tweets_by_id.setdefault(tweet.id, tweet)


@browser(headless=True, block_images=True, reuse_driver=False)
def run_search(driver: Driver, data: SearchQuery | dict[str, object]) -> list[dict[str, object]]:
    query = SearchQuery.from_input(data)
    crawler = TwitterSearchCrawler()
    result = crawler.crawl_with_driver(driver, query, scroll_rounds=1, scroll_pause_seconds=1.0)
    return [tweet.to_dict() for tweet in result.tweets]


def result_to_json(result: CrawlResult) -> str:
    return json.dumps(result.to_dict(), indent=2, sort_keys=True)

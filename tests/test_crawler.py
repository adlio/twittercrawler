from pathlib import Path

from twittercrawler.crawler import TwitterSearchCrawler
from twittercrawler.models import SearchQuery

FIXTURE_1 = Path(__file__).parent / "fixtures" / "twitter_search.html"
FIXTURE_2 = Path(__file__).parent / "fixtures" / "twitter_search_page2.html"


class FakeDriver:
    def __init__(self, pages: list[str]) -> None:
        self._pages = pages
        self._index = 0
        self.page_html = pages[self._index]
        self.visited_urls: list[str] = []
        self.scrolls = 0
        self.sleeps: list[float] = []

    def get(self, url: str) -> None:
        self.visited_urls.append(url)
        self.page_html = self._pages[self._index]

    def scroll_to_bottom(self) -> None:
        self.scrolls += 1
        self._index = min(self._index + 1, len(self._pages) - 1)
        self.page_html = self._pages[self._index]

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)


def test_build_search_url_includes_filters() -> None:
    crawler = TwitterSearchCrawler()
    query = SearchQuery.from_input(
        {
            "query": "botasaurus test",
            "mode": "latest",
            "language": "en",
            "since": "2026-04-01",
            "until": "2026-04-30",
        }
    )

    assert crawler.build_search_url(query) == (
        "https://x.com/search?q=botasaurus+test+lang%3Aen+since%3A2026-04-01+until%3A2026-04-30"
        "&src=typed_query&f=live"
    )


def test_crawl_with_driver_deduplicates_across_scrolls() -> None:
    crawler = TwitterSearchCrawler()
    driver = FakeDriver([FIXTURE_1.read_text(), FIXTURE_2.read_text()])
    query = SearchQuery(query="AI agents", mode="top")

    result = crawler.crawl_with_driver(driver, query, scroll_rounds=1, scroll_pause_seconds=0.25)

    assert driver.visited_urls == ["https://x.com/search?q=AI+agents&src=typed_query"]
    assert driver.scrolls == 1
    assert driver.sleeps == [0.25]
    assert [tweet.id for tweet in result.tweets] == [
        "1910000000000000001",
        "1910000000000000002",
        "1910000000000000003",
    ]

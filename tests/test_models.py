from datetime import date

import pytest

from twittercrawler.crawler import TwitterSearchCrawler, result_to_json
from twittercrawler.models import CrawlResult, SearchQuery, Tweet


def test_search_query_from_string_and_to_dict() -> None:
    query = SearchQuery.from_input("hello world")
    result = CrawlResult(query=query, tweets=[])

    assert query.query == "hello world"
    assert result.to_dict()["query"]["mode"] == "top"


def test_search_query_rejects_unsupported_payload() -> None:
    with pytest.raises(TypeError):
        SearchQuery.from_input(123)  # type: ignore[arg-type]


def test_search_query_accepts_date_objects() -> None:
    query = SearchQuery.from_input(
        {
            "query": "botasaurus",
            "since": date(2026, 4, 1),
            "until": date(2026, 4, 30),
        }
    )

    assert query.to_search_operators() == "botasaurus since:2026-04-01 until:2026-04-30"


def test_result_to_json_serializes_tweets() -> None:
    query = SearchQuery(query="ai")
    tweet = Tweet(
        id="1",
        url="https://x.com/test/status/1",
        author_handle="test",
        display_name="Test",
        text="hello",
    )

    payload = result_to_json(CrawlResult(query=query, tweets=[tweet]))

    assert '"author_handle": "test"' in payload
    assert '"query": "ai"' in payload


def test_build_search_url_rejects_unknown_mode() -> None:
    crawler = TwitterSearchCrawler()
    with pytest.raises(ValueError):
        crawler.build_search_url(SearchQuery(query="ai", mode="people"))

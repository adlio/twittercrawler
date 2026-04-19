from pathlib import Path

import pytest

from twittercrawler.extractors import extract_tweets, parse_engagement_count

FIXTURE = Path(__file__).parent / "fixtures" / "twitter_search.html"


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, 0),
        ("", 0),
        ("12", 12),
        ("8,888", 8888),
        ("1.2K", 1200),
        ("56.7K", 56700),
        ("3M", 3000000),
    ],
)
def test_parse_engagement_count(raw: str | None, expected: int) -> None:
    assert parse_engagement_count(raw) == expected


def test_extract_tweets_from_fixture() -> None:
    tweets = extract_tweets(FIXTURE.read_text())

    assert len(tweets) == 2
    first = tweets[0]
    assert first.id == "1910000000000000001"
    assert first.url == "https://x.com/OpenAI/status/1910000000000000001"
    assert first.author_handle == "OpenAI"
    assert first.display_name == "OpenAI"
    assert first.text == "Shipping a new research preview today."
    assert first.posted_at == "2026-04-18T18:00:00.000Z"
    assert first.reply_count == 12
    assert first.repost_count == 34
    assert first.like_count == 1200
    assert first.view_count == 56700
    assert first.media_urls == ["https://pbs.twimg.com/media/example-1.jpg"]

    second = tweets[1]
    assert second.id == "1910000000000000002"
    assert second.author_handle == "ada"
    assert second.like_count == 240
    assert second.media_urls == []

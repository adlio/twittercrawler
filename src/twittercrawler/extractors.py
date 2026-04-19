from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from twittercrawler.models import Tweet

_METRIC_SUFFIXES = {
    "K": 1_000,
    "M": 1_000_000,
    "B": 1_000_000_000,
}


def parse_engagement_count(value: str | None) -> int:
    if value is None:
        return 0
    cleaned = value.strip().upper().replace(",", "")
    if not cleaned:
        return 0
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)([KMB])?", cleaned)
    if not match:
        digits = re.sub(r"\D+", "", cleaned)
        return int(digits) if digits else 0
    amount = float(match.group(1))
    suffix = match.group(2)
    multiplier = _METRIC_SUFFIXES.get(suffix, 1)
    return int(amount * multiplier)


def extract_tweets(html: str, base_url: str = "https://x.com") -> list[Tweet]:
    soup = BeautifulSoup(html, "lxml")
    tweets: list[Tweet] = []
    for article in soup.select('article[data-testid="tweet"]'):
        tweet = extract_tweet(article, base_url=base_url)
        if tweet is not None:
            tweets.append(tweet)
    return tweets


def extract_tweet(article: Tag, base_url: str = "https://x.com") -> Tweet | None:
    status_link = article.select_one('a[href*="/status/"]')
    if status_link is None or not status_link.get("href"):
        return None
    href = status_link["href"]
    tweet_id = href.rstrip("/").split("/")[-1]

    user_name_block = article.select_one('[data-testid="User-Name"]')
    display_name = _first_text(user_name_block.select('span')) if user_name_block else ""
    author_link = user_name_block.select_one('a[href^="/"]') if user_name_block else None
    author_handle = author_link.get("href", "/").strip("/") if author_link else ""

    text_block = article.select_one('[data-testid="tweetText"]')
    text = " ".join(part.get_text(" ", strip=True) for part in text_block.select('[lang], span')) if text_block else ""
    posted_at = None
    time_node = article.select_one("time")
    if time_node is not None:
        posted_at = time_node.get("datetime")

    media_urls = []
    for image in article.select('img[src]'):
        src = image.get("src", "")
        if src and "profile_images" not in src and src not in media_urls:
            media_urls.append(src)

    return Tweet(
        id=tweet_id,
        url=urljoin(base_url, href),
        author_handle=author_handle,
        display_name=display_name,
        text=_normalize_whitespace(text),
        posted_at=posted_at,
        reply_count=_metric_by_testid(article, "reply"),
        repost_count=_metric_by_testid(article, "retweet"),
        like_count=_metric_by_testid(article, "like"),
        quote_count=_metric_by_testid(article, "quote"),
        view_count=_metric_by_testid(article, "viewCount"),
        media_urls=media_urls,
    )


def _metric_by_testid(article: Tag, testid: str) -> int:
    node = article.select_one(f'[data-testid="{testid}"]')
    if node is None:
        return 0
    value = node.get_text(" ", strip=True)
    return parse_engagement_count(value)


def _first_text(nodes: list[Tag]) -> str:
    for node in nodes:
        text = _normalize_whitespace(node.get_text(" ", strip=True))
        if text:
            return text
    return ""


def _normalize_whitespace(value: str) -> str:
    return " ".join(value.split())

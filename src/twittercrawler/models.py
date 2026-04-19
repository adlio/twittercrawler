from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from typing import Any


@dataclass(slots=True)
class Tweet:
    id: str
    url: str
    author_handle: str
    display_name: str
    text: str
    posted_at: str | None = None
    reply_count: int = 0
    repost_count: int = 0
    like_count: int = 0
    quote_count: int = 0
    view_count: int = 0
    media_urls: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SearchQuery:
    query: str
    mode: str = "top"
    language: str | None = None
    since: date | None = None
    until: date | None = None

    @classmethod
    def from_input(cls, value: "SearchQuery | dict[str, Any] | str") -> "SearchQuery":
        if isinstance(value, cls):
            return value
        if isinstance(value, str):
            return cls(query=value)
        if not isinstance(value, dict):
            raise TypeError(f"Unsupported search query payload: {type(value)!r}")

        def parse_date(raw: Any) -> date | None:
            if raw in (None, ""):
                return None
            if isinstance(raw, date):
                return raw
            return datetime.fromisoformat(str(raw)).date()

        return cls(
            query=str(value["query"]),
            mode=str(value.get("mode", "top")),
            language=value.get("language"),
            since=parse_date(value.get("since")),
            until=parse_date(value.get("until")),
        )

    def to_search_operators(self) -> str:
        operators = [self.query.strip()]
        if self.language:
            operators.append(f"lang:{self.language}")
        if self.since:
            operators.append(f"since:{self.since.isoformat()}")
        if self.until:
            operators.append(f"until:{self.until.isoformat()}")
        return " ".join(part for part in operators if part)


@dataclass(slots=True)
class CrawlResult:
    query: SearchQuery
    tweets: list[Tweet]

    def to_dict(self) -> dict[str, Any]:
        return {
            "query": {
                "query": self.query.query,
                "mode": self.query.mode,
                "language": self.query.language,
                "since": self.query.since.isoformat() if self.query.since else None,
                "until": self.query.until.isoformat() if self.query.until else None,
            },
            "tweets": [tweet.to_dict() for tweet in self.tweets],
        }

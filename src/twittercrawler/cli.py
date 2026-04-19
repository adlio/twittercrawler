from __future__ import annotations

import argparse
import json
from typing import Sequence

from twittercrawler.crawler import run_search
from twittercrawler.models import SearchQuery


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Crawl Twitter/X search results with Botasaurus")
    parser.add_argument("query", help="Search query, for example: from:openai AI agents")
    parser.add_argument("--mode", choices=["top", "latest"], default="top")
    parser.add_argument("--language", help="Optional Twitter/X lang: operator value, for example en")
    parser.add_argument("--since", help="Optional YYYY-MM-DD lower date bound")
    parser.add_argument("--until", help="Optional YYYY-MM-DD upper date bound")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    query = SearchQuery.from_input(
        {
            "query": args.query,
            "mode": args.mode,
            "language": args.language,
            "since": args.since,
            "until": args.until,
        }
    )
    results = run_search(query)
    print(json.dumps(results, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

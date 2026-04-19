# twittercrawler

Standalone Python package for crawling Twitter/X search results with Botasaurus.

This repository was bootstrapped by auditing `/home/aaron/Repos/tampermonkey-crawler` for Twitter/X code first. No Twitter/X-specific crawler, fixtures, or docs were present there, so this repo is a fresh scaffold rather than a code migration. The source monorepo did provide a useful pattern to emulate: pure extractors, fixture-driven tests, and thin runtime orchestration.

## What is included

- `src/twittercrawler/extractors.py`: pure HTML-to-structured-data extraction for tweet cards.
- `src/twittercrawler/crawler.py`: Botasaurus-oriented runtime that builds X search URLs, drives a browser, scrolls, and deduplicates tweets.
- `src/twittercrawler/cli.py`: small command-line entrypoint exposed as `twittercrawler`.
- `tests/fixtures/`: offline HTML fixtures that let tests run headlessly without hitting X.
- `docs/migration-audit.md`: notes from the source-repo audit.
- `docs/architecture.md`: module layout and runtime/test strategy.

## Architecture

The package intentionally separates two concerns:

1. Extraction layer
   - Parses saved Twitter/X HTML with BeautifulSoup.
   - Produces normalized `Tweet` dataclasses.
   - Stays deterministic and easy to test offline.

2. Runtime layer
   - Uses Botasaurus `@browser(...)` as the main crawler entrypoint.
   - Builds `/search` URLs with query operators like `lang:`, `since:`, and `until:`.
   - Scrolls for additional results and deduplicates by tweet id.

This mirrors the strongest idea in the source monorepo: keep DOM parsing pure and separately testable from browser automation.

## Quick start

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -U pip
pip install -e .[dev]
```

Run tests:

```bash
.venv/bin/python -m pytest
```

Run the CLI against a real browser session:

```bash
twittercrawler "from:openai AI agents" --mode latest --language en --since 2026-04-01
```

## Example usage in Python

```python
from twittercrawler.crawler import run_search
from twittercrawler.models import SearchQuery

results = run_search(
    SearchQuery(
        query="from:openai AI agents",
        mode="latest",
        language="en",
    )
)
```

## Limitations

- Twitter/X markup changes frequently, so selectors will need regular fixture updates.
- The included tests validate extraction and crawl orchestration with mocked driver behavior, not live X sessions.
- Authentication, rate limiting, and anti-bot handling are out of scope for this initial scaffold.
- The default runtime currently crawls search results only, not profiles, threads, or media timelines.

## Development

```bash
make setup
make test
```

## Repository status

This is a useful starting point, not a finished production scraper. The next practical steps are authenticated session support, richer scroll termination logic, and capturing new fixtures from real X pages as selectors evolve.

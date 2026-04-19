# Architecture

`twittercrawler` is intentionally small and split into testable layers.

## Modules

- `twittercrawler.models`
  - dataclasses for `SearchQuery`, `Tweet`, and `CrawlResult`
- `twittercrawler.extractors`
  - pure parsing helpers for Twitter/X search-result HTML
  - no browser or network side effects
- `twittercrawler.crawler`
  - Botasaurus-powered runtime
  - search URL building
  - page collection, scrolling, deduplication
- `twittercrawler.cli`
  - command-line entrypoint for running crawls

## Runtime flow

1. Build a search URL from a `SearchQuery`
2. Open the URL with a Botasaurus `Driver`
3. Parse the initial `page_html`
4. Optionally scroll and re-parse more HTML snapshots
5. Deduplicate tweets by tweet id
6. Return structured JSON-friendly results

## Testing strategy

The tests avoid live Twitter/X traffic.

- extractor tests use saved HTML fixtures
- crawler tests use a fake driver with deterministic HTML pages
- CLI tests mock `run_search` to verify output behavior

This keeps the repository safe to run in CI and makes selector regressions easy to catch.

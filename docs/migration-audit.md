# Migration audit

Date: 2026-04-18

Source repo audited: `/home/aaron/Repos/tampermonkey-crawler`
Target repo: `/home/aaron/Repos/twittercrawler`

## Audit method

I searched the source monorepo for:

- file names and content containing `twitter`
- `x.com`
- `twitter.com`
- `tweet` / `tweets`
- crawler docs and fixtures that could be adapted

## Findings

No Twitter/X-specific crawler implementation was present in the source monorepo.

The source repo currently contains crawlers and docs for:

- LinkedIn
- CarMax
- Carvana
- Autotrader
- Lexus
- Toyota
- dealer platform sites

## What was reused conceptually

Although there was no Twitter/X code to migrate, the new package intentionally adopts several strong patterns from the source monorepo:

- pure extractor functions separated from browser orchestration
- fixture-based automated tests
- crawler-specific models and runtime logic kept small and explicit
- documentation that explains architecture and limitations

## Migration outcome

Because no legacy Twitter/X source existed, this repository is a clean standalone Python scaffold built around Botasaurus rather than a direct source migration.

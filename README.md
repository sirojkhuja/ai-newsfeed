# ai-newsfeed

An hourly digest of practitioner AI news — Claude Code, Anthropic, agentic workflows, tools, practices and examples —
summarised by Claude and published as JSON for a phone app and a desktop dashboard.

**See it live:** https://sirojkhuja.github.io/ai-newsfeed/ (a static page in `docs/` that reads `latest.json`).

```
GitHub Actions, every hour at :07
  fetch ~25 sources ─▶ new items only ─▶ claude -p (Haiku, no tools): keep or drop, score, 1–3 points
                                        Claude Code releases ─▶ grouped points: new / changes / fixes
  └─ commits to the `data` branch:  latest.json (last 72 h)   digests/YYYY/MM/DD/HH.json (30 days)
```

- **Practitioner news only.** Funding, lawsuits, policy, politics, hiring and opinion with no practical content are
  dropped; each digest lists what was dropped and why.
- **Russian articles keep Russian summaries.**
- **Duplicates fold together:** the same story from another source becomes an "also on" link on the first card.
- **Nothing is lost on failure:** an item is marked seen only after Claude judged it, so a failed run retries next hour.

## Read the feed

`https://raw.githubusercontent.com/sirojkhuja/ai-newsfeed/data/latest.json` — `{updated, version, items: [card]}`.
A card: `id, kind (article|release), url, title, source, source_name, lang, topic, score (1–5), points, published,
added, also[]`; a release card adds `release: {versions, new, changed, fixes, enterprise_count, other_count}`.

## Run locally

```bash
python3 -m newsfeed sources                 # fetch every source once, count items
NEWSFEED_DATA=/tmp/news python3 -m newsfeed run --dry-run   # judge and print, write nothing
python3 -m newsfeed show data/digests/2026/12/09/10.json
python3 -m unittest discover -s tests -t . && python3 scripts/check.py
```

Python 3.9+, standard library only. Claude Code must be logged in (`claude -p` works).

## Change the sources

Edit `sources.json`: `kind` is `feed` (RSS/Atom), `releases` (a GitHub releases Atom feed) or `anthropic_page`.

## Setup (once)

1. `claude setup-token` → copy the token → `gh secret set CLAUDE_CODE_OAUTH_TOKEN -R sirojkhuja/ai-newsfeed`.
2. Run the `hourly` workflow by hand once (Actions → hourly → Run workflow) and read the digest it commits.

See [SECURITY.md](SECURITY.md) for how the public repository is kept safe.

## The Signal app (Android)

`app/` is a Flutter app that reads `latest.json`, keeps 30 days on the phone, checks about once an hour in the
background (Android WorkManager) and sends one notification per check that found new items. Filters: unread, topic,
Russian. Tapping a card opens the article in the browser (only `http(s)` links are ever opened).

```bash
cd app && flutter test && flutter build apk --release --split-per-abi --target-platform android-arm64
adb install -r build/app/outputs/flutter-apk/app-arm64-v8a-release.apk
```

## License

MIT, see [LICENSE](LICENSE).

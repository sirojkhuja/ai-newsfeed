"""One hourly run: fetch every source, pick what is new, summarise it, write the digest and latest.json.

An item is marked seen only once Claude has judged it, so a failed call is retried next hour."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from . import cards, config, fetch, store, summarize
from .fetch import page


def collect(sources):
    def one(src):
        try:
            return src, fetch.read(src), None
        except Exception as e:
            return src, [], "%s: %s" % (type(e).__name__, str(e)[:160])
    items, failed = [], []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for src, got, err in pool.map(one, sources):
            items.extend(got)
            if err:
                failed.append({"source": src["id"], "error": err})
    return items, failed


def select(items, seen, now, first_run):
    """New, fresh items, newest first, capped. Returns (articles, releases, marked) — `marked` are ids to record
    as seen without judging: undated links on the first run, and the overflow past MAX_ITEMS_PER_RUN."""
    fresh_after = (now - timedelta(hours=config.FRESH_HOURS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    new, marked, ids = [], [], set()
    for it in items:
        if it["id"] in seen or it["id"] in ids:
            continue
        ids.add(it["id"])
        if it["published"] is None and first_run or (it["published"] or stamp) < fresh_after:
            marked.append(it["id"])
            continue
        new.append(it)
    new.sort(key=lambda i: i["published"] or stamp, reverse=True)
    releases = [i for i in new if i["kind"] == "release"]
    articles = [i for i in new if i["kind"] != "release"]
    marked += [i["id"] for i in articles[config.MAX_ITEMS_PER_RUN:]]
    return articles[:config.MAX_ITEMS_PER_RUN], releases, marked


def run(write=True):
    now = store.utcnow()
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    sources = json.loads(config.SOURCES.read_text())["sources"]
    items, failed = collect(sources)
    seen = store.load_seen()
    first_run = seen is None
    seen = seen or {}
    articles, releases, marked = select(items, seen, now, first_run)
    page.enrich(articles)
    latest = store.load_latest()["items"]
    day_ago = (now - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    recent = [i for i in latest if i["added"] >= day_ago]
    digest = {"hour": now.strftime("%Y-%m-%dT%H:00Z"), "generated": stamp, "fetched": len(items),
              "new": len(articles) + len(releases), "skipped_unjudged": len(marked), "failed_sources": failed,
              "kept": [], "merged": [], "dropped": [], "errors": [], "cost_usd": 0.0}
    judged = list(marked)
    if articles:
        try:
            verdicts, cost = summarize.articles(articles, recent)
            digest["cost_usd"] += cost
            judged += cards.apply_articles(articles, verdicts, digest, latest, stamp)
        except Exception as e:
            digest["errors"].append("articles: %s" % str(e)[:300])
    for source in sorted({r["source"] for r in releases}):
        group = [r for r in releases if r["source"] == source]
        try:
            summary, cost = summarize.release(group)
            digest["cost_usd"] += cost
            digest["kept"].append(cards.release_card(group, summary, stamp))
            judged += [r["id"] for r in group]
        except Exception as e:
            digest["errors"].append("releases %s: %s" % (source, str(e)[:300]))
    digest["kept"].sort(key=lambda c: (c["kind"] != "release", -c["score"]))
    digest["cost_usd"] = round(digest["cost_usd"], 4)
    if write:
        ts = int(now.timestamp())
        seen.update({i: ts for i in judged})
        store.save_digest(now, digest)
        store.save_latest(digest["kept"] + latest, now)
        store.save_seen(seen)
        store.prune_digests(now)
    return digest

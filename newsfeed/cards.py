"""Turn Claude's verdicts into the cards stored in a digest and in latest.json.

Card: {id, kind, url, title, source, source_name, lang, topic, score, points, published, added, also[, release]}
Every URL on a card comes from the fetched item, never from Claude's answer."""


def article_card(it, v, stamp):
    return {"id": it["id"], "kind": "article", "url": it["url"], "title": it["title"], "source": it["source"],
            "source_name": it["source_name"], "lang": it.get("lang"), "topic": v["topic"], "score": v["score"],
            "points": v["points"], "published": it["published"], "added": stamp, "also": []}


def apply_articles(articles, verdicts, digest, latest, stamp):
    """Fill digest kept/merged/dropped; add 'also on' links to earlier cards. Returns the ids that were judged."""
    judged, by_index = [], {}
    by_id = {c["id"]: c for c in latest}
    for n, it in enumerate(articles):
        v = verdicts.get(n)
        if v is None:
            continue
        judged.append(it["id"])
        if not v["keep"]:
            digest["dropped"].append({"title": it["title"], "source": it["source_name"], "url": it["url"],
                                      "reason": v["reason"]})
            continue
        target = by_index.get(v["same_as"]) if (v["same_as"] or "").startswith("i:") else by_id.get(v["same_as"])
        if target is not None:
            target["also"].append({"source_name": it["source_name"], "url": it["url"]})
            digest["merged"].append({"title": it["title"], "source": it["source_name"], "into": target["id"]})
            continue
        card = article_card(it, v, stamp)
        by_index["i:%d" % n] = card
        digest["kept"].append(card)
    return judged


def _version_label(versions, group):
    vs = versions or [g["title"].rsplit(" ", 1)[-1] for g in reversed(group)]
    return vs[0] if len(vs) == 1 else "%s – %s" % (vs[0], vs[-1])


def release_card(group, summary, stamp):
    newest = group[0]
    name = newest["source_name"]
    return {"id": newest["id"], "kind": "release", "url": newest["url"],
            "title": "%s %s" % (name, _version_label(summary["versions"], group)), "source": newest["source"],
            "source_name": name, "lang": None, "topic": "claude-code", "score": 5,
            "points": summary["new"][:2], "published": newest["published"], "added": stamp, "also": [],
            "release": summary}

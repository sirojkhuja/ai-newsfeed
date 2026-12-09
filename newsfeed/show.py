"""Print a digest (or latest.json) as plain text, the way a person would read it."""
import json
import textwrap


def _wrap(s, indent):
    return textwrap.fill(s, 100, initial_indent=indent, subsequent_indent=" " * len(indent))


def card(c):
    lines = ["[%d] %s — %s" % (c["score"], c["title"], c["source_name"]), "    " + c["url"]]
    r = c.get("release")
    if r:
        for label, key in (("New", "new"), ("Changes", "changed"), ("Fixes that may affect you", "fixes")):
            if r[key]:
                lines.append("    %s:" % label)
                lines += [_wrap(p, "      - ") for p in r[key]]
        lines.append("    (left out: %d enterprise, %d other)" % (r["enterprise_count"], r["other_count"]))
    else:
        lines += [_wrap(p, "    - ") for p in c["points"]]
    if c.get("also"):
        lines.append("    also on: " + ", ".join(a["source_name"] for a in c["also"]))
    return "\n".join(lines)


def digest(d, dropped=True):
    out = ["Digest %s — fetched %d, new %d, kept %d, merged %d, dropped %d, cost $%.4f" % (
        d["hour"], d["fetched"], d["new"], len(d["kept"]), len(d["merged"]), len(d["dropped"]), d["cost_usd"])]
    for f in d["failed_sources"]:
        out.append("  source failed: %s (%s)" % (f["source"], f["error"]))
    for e in d["errors"]:
        out.append("  ERROR: " + e)
    out += ["", *[card(c) + "\n" for c in d["kept"]]]
    if dropped and d["dropped"]:
        out.append("Dropped:")
        out += ["  - %s (%s): %s" % (x["title"][:80], x["source"], x["reason"]) for x in d["dropped"]]
    return "\n".join(out)


def latest(path):
    d = json.loads(path.read_text())
    return "latest.json updated %s, %d items\n\n" % (d["updated"], len(d["items"])) + \
        "\n".join(card(c) + "\n" for c in d["items"])
